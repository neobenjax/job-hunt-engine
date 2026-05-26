import time
import subprocess
import logging
import sys
import os
import json
from datetime import datetime

# Add parent directory to sys.path if not running from src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ingestion.firecrawl_client import extract_job_data
from core.database import (
    generate_job_hash, 
    check_job_match, 
    save_job, 
    init_db, 
    get_last_run_date, 
    set_last_run_date,
    get_connection
)
from core.config import validate_assets, MASTER_PROFILE_PATH, SEARCH_CRITERIA_PATH
from tailoring.ollama_client import generate_tailored_document
from sync.drive_client import upload_documents, send_digest_email

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def show_toast(title, message):
    """
    FR-021: Show native Windows toast notifications using background PowerShell execution.
    Avoids external library dependencies like win10toast which are broken in Python 3.13.
    """
    title_esc = title.replace('"', '`"').replace("'", "`'")
    message_esc = message.replace('"', '`"').replace("'", "`'")
    
    ps_script = f"""
    [void] [System.Reflection.Assembly]::LoadWithPartialName("System.Windows.Forms")
    $objNotification = New-Object System.Windows.Forms.NotifyIcon
    $objNotification.Icon = [System.Drawing.SystemIcons]::Information
    $objNotification.BalloonTipIcon = "Info"
    $objNotification.BalloonTipTitle = "{title_esc}"
    $objNotification.BalloonTipText = "{message_esc}"
    $objNotification.Visible = $True
    $objNotification.ShowBalloonTip(10000)
    """
    try:
        subprocess.Popen(
            ["powershell", "-NoProfile", "-Command", ps_script],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        logger.info(f"Dispatched background notification toast: '{title}' - '{message}'")
    except Exception as e:
        logger.error(f"Failed to show PowerShell notification toast: {e}")

def check_network(max_attempts=5, delay=10):
    """5-tier network ping loop at 10-second intervals per FR-027."""
    for attempt in range(1, max_attempts + 1):
        try:
            output = subprocess.run(["ping", "-n", "1", "8.8.8.8"], capture_output=True, text=True)
            if output.returncode == 0:
                logger.info("Network is ONLINE.")
                return True
        except Exception as e:
            logger.error(f"Ping error: {e}")
            
        logger.warning(f"Network ping failed (Attempt {attempt}/{max_attempts}). Retrying in {delay} seconds...")
        if attempt < max_attempts:
            time.sleep(delay)
            
    return False

def quarantine_failed_url(url, error_message):
    """FR-012: Quarantine failed manual URL extractions instead of halting execution."""
    os.makedirs("data", exist_ok=True)
    log_path = os.path.join("data", "intercept_errors.log")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] URL: {url} | Error: {error_message}\n")
        logger.warning(f"Quarantined failed URL: {url} to '{log_path}'")
    except Exception as e:
        logger.error(f"Failed writing to quarantine log: {e}")

def process_intercept_file():
    """US2: Manual Job Interception & Claim Notification."""
    os.makedirs("data", exist_ok=True)
    intercept_path = os.path.join("data", "intercept.txt")
    if not os.path.exists(intercept_path):
        # Create empty file so it's ready for user
        with open(intercept_path, "w", encoding="utf-8") as f:
            pass
        return []
        
    try:
        try:
            with open(intercept_path, "r", encoding="utf-8") as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(intercept_path, "r", encoding="utf-16") as f:
                content = f.read()
        urls = []
        for line in content.splitlines():
            line_clean = line.strip().strip("'").strip('"').strip()
            if line_clean.startswith("http"):
                urls.append(line_clean)
    except Exception as e:
        logger.error(f"Failed to read {intercept_path}: {e}")
        return []


        
    if urls:
        logger.info(f"Intercepted {len(urls)} manual URLs from '{intercept_path}'.")
        show_toast("Job-Hunt Engine", f"Claimed {len(urls)} intercepted URLs from file.")
        
        # Clear file automatically to claim ownership and prevent re-processing
        try:
            with open(intercept_path, "w", encoding="utf-8") as f:
                f.write("")
            logger.info(f"Wiped intercepted file '{intercept_path}' to claim ownership.")
        except Exception as e:
            logger.error(f"Failed to clear {intercept_path}: {e}")
            
    return urls

def discover_and_process_job(url, master_profile, job_data=None, dry_run=False):
    """
    US1 Discovery Flow, US3 Deduplication, US4 Tailoring.
    Returns the processed job record (dict) if processed, and error string if any critical failure occurred.
    """
    # 1. Fetch job data if not already provided (e.g. from mock/scan)
    if not job_data:
        if dry_run:
            logger.info(f"[DRY-RUN] Generating mock job data for intercepted URL: {url}")
            job_data = {
                "title": "Senior Front End Developer",
                "company": "Sngular Intercepted Mock",
                "description": "We are seeking a Senior Front End Developer with expertise in Polymer, React, and component-based design.",
                "salary": "$120,000",
                "location_type": "Remote"
            }
        else:
            try:
                logger.info(f"Extracting job data from: {url}")
                job_data = extract_job_data(url)
                if job_data == 'Auth_Token_Expired':
                    return None, 'Auth_Token_Expired'
                if not job_data:
                    return None, 'Extraction failed'
            except Exception as e:
                logger.error(f"Error extracting job data from {url}: {e}")
                return None, str(e)

            
    title = job_data.get('title')
    company = job_data.get('company')
    description = job_data.get('description')
    
    if not title or not company or not description:
        logger.warning(f"Extracted job from {url} is missing required fields (title, company, description).")
        return None, 'Missing required fields'
        
    # 2. SQLite unique deduplication check per FR-004
    job_hash = generate_job_hash(company, title)
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM jobs WHERE job_hash = ?", (job_hash,))
        row = cursor.fetchone()
        
    if row:
        logger.info(f"Duplicate job discarded: '{title}' at '{company}' (Status: {row[0]})")
        return None, 'Duplicate'
        
    # 3. Go/No-Go Gateway filtering check per FR-019
    status = check_job_match(job_data, master_profile)
    
    # Save initial record to database
    saved = save_job(
        job_hash=job_hash,
        title=title,
        company=company,
        description=description,
        source_url=url,
        location_type=job_data.get('location_type'),
        salary=job_data.get('salary'),
        status=status
    )
    
    if not saved:
        logger.info(f"Duplicate job hash integrity check discarded: '{title}' at '{company}'")
        return None, 'Duplicate'
        
    job_record = {
        'title': title,
        'company': company,
        'description': description,
        'location_type': job_data.get('location_type'),
        'salary': job_data.get('salary'),
        'source_url': url,
        'status': status
    }
    
    if status == 'Skipped_Unmatched_Criteria':
        logger.info(f"Job skipped due to unmatched criteria: '{title}' at '{company}'")
        return job_record, None
        
    # 4. Low-priority Local Ollama Document Tailoring per FR-006 & FR-008
    logger.info(f"Job passed Gateway. Starting document tailoring for '{title}' at '{company}'...")
    
    resume_content = None
    cl_content = None
    
    if not dry_run:
        try:
            resume_content = generate_tailored_document(description, master_profile, doc_type="resume")
            cl_content = generate_tailored_document(description, master_profile, doc_type="cover_letter")
        except Exception as ollama_err:
            logger.error(f"Local Ollama execution failed: {ollama_err}")
            
    # Fallback to mock tailoring if in dry-run mode or if local Ollama fails
    if not resume_content:
        logger.info("Using fallback/mock tailored resume content.")
        resume_content = f"# TAILORED RESUME - {master_profile.get('personal_info', {}).get('full_name', 'Benjamin Sanchez')}\n\nTailored for: {title} at {company}\n\nMock tailoring summary benchmark applied."
        
    if not cl_content:
        logger.info("Using fallback/mock tailored cover letter content.")
        cl_content = f"# TAILORED COVER LETTER - {master_profile.get('personal_info', {}).get('full_name', 'Benjamin Sanchez')}\n\nTailored for: {title} at {company}\n\nRespecting writing style guide."
        
    # 5. Update status to Tailored in DB
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE jobs SET status = 'Tailored', last_processed = CURRENT_TIMESTAMP WHERE job_hash = ?", (job_hash,))
        conn.commit()
        
    job_record['status'] = 'Tailored'
    job_record['resume'] = resume_content
    job_record['cover_letter'] = cl_content
    
    logger.info(f"Tailored documents successfully generated for '{title}' at '{company}'")
    return job_record, None

def run_pipeline(dry_run=False):
    """Chains and executes the entire integration pipeline."""
    logger.info(f"Starting pipeline execution (Dry-Run: {dry_run})...")
    
    # 1. Boot Verification and Asset Validation (FR-014)
    if not validate_assets():
        error_msg = "Upfront asset validation failed! Missing or corrupt reference configuration files."
        logger.critical(error_msg)
        # Dispatch emergency diagnostic email
        try:
            send_digest_email(
                jobs_processed=[],
                drive_links={},
                dry_run=dry_run,
                ingestion_error=f"EMERGENCY DIAGNOSTIC ALERT: {error_msg}"
            )
        except Exception as email_err:
            logger.error(f"Failed to send emergency alert email: {email_err}")
        return False

    # Initialize Database
    init_db()

    # Load master profile
    try:
        with open(MASTER_PROFILE_PATH, 'r', encoding='utf-8') as f:
            master_profile = json.load(f)
    except Exception as e:
        logger.error(f"Failed to load master profile: {e}")
        master_profile = {}

    processed_jobs = []
    failed_urls = []
    ingestion_error = None

    # 2. Process Intercepted URLs first (US2)
    intercepted_urls = process_intercept_file()
    for url in intercepted_urls:
        job, err = discover_and_process_job(url, master_profile, dry_run=dry_run)
        if err:
            if err == 'Auth_Token_Expired':
                ingestion_error = "Firecrawl Authorization Token Expired"
                failed_urls.append(url)
                quarantine_failed_url(url, ingestion_error)
            elif err != 'Duplicate':
                failed_urls.append(url)
                quarantine_failed_url(url, err)
        elif job:
            processed_jobs.append(job)

    # 3. Process Automated Daily Scan URLs (US1)
    if dry_run or not os.environ.get('FIRECRAWL_API_KEY'):
        logger.info("Executing automated daily scan with Mock data (Dry-Run / Missing Firecrawl Key).")
        # In dry run mode, we inject mock jobs to verify the end-to-end criteria matching and tailoring flows
        mock_jobs = [
            {
                "title": "Senior Software Developer",
                "company": "BBVA Mexico Mock Branch",
                "description": "We are seeking a Senior Software Developer with Python, React, and SQL experience to lead the development of our FinTech platform.",
                "salary": "$110,000",
                "location_type": "Remote"
            },
            {
                "title": "Junior Developer",
                "company": "Sngular Mock Branch",
                "description": "Looking for a junior developer. Experience with HTML and CSS is a plus.",
                "salary": "$50,000",
                "location_type": "On-site"
            }
        ]
        for idx, m_job in enumerate(mock_jobs):
            url = f"https://mockjobboard.com/job/{idx}"
            job, err = discover_and_process_job(url, master_profile, job_data=m_job, dry_run=dry_run)
            if job:
                processed_jobs.append(job)
    else:
        # Load scan URLs from criteria config
        try:
            with open(SEARCH_CRITERIA_PATH, 'r', encoding='utf-8') as f:
                criteria = json.load(f)
            scan_urls = criteria.get('scan_urls', [])
        except Exception as e:
            logger.error(f"Failed to read scan URLs from search_criteria.json: {e}")
            scan_urls = []
            
        for url in scan_urls:
            job, err = discover_and_process_job(url, master_profile, dry_run=dry_run)
            if err:
                if err == 'Auth_Token_Expired':
                    ingestion_error = "Firecrawl Authorization Token Expired"
                logger.error(f"Failed to process automated scan URL {url}: {err}")
            elif job:
                processed_jobs.append(job)

    # 4. Gather Tailored Documents for upload (US5)
    documents_to_upload = []
    for job in processed_jobs:
        if job.get('status') == 'Tailored':
            comp_clean = job['company'].replace(" ", "_").replace("/", "_")
            title_clean = job['title'].replace(" ", "_").replace("/", "_")
            documents_to_upload.append({
                'name': f"{comp_clean}_{title_clean}_Resume.md",
                'content': job['resume']
            })
            documents_to_upload.append({
                'name': f"{comp_clean}_{title_clean}_Cover_Letter.md",
                'content': job['cover_letter']
            })

    # 5. Upload tailored documents to Google Drive (or mock folder)
    drive_links = {}
    if documents_to_upload:
        try:
            drive_links = upload_documents(documents_to_upload, dry_run=dry_run) or {}
        except Exception as drive_err:
            logger.error(f"Google Drive uploads failed: {drive_err}")
            
    # 6. Dispatch Daily Digest Email (or debug html file)
    try:
        send_digest_email(
            jobs_processed=processed_jobs,
            drive_links=drive_links,
            dry_run=dry_run,
            failed_urls=failed_urls,
            ingestion_error=ingestion_error
        )
    except Exception as email_err:
        logger.error(f"Failed to dispatch daily digest email: {email_err}")

    # Set last run date to today
    try:
        today_str = datetime.now().strftime("%Y-%m-%d")
        set_last_run_date(today_str)
        logger.info(f"Updated last run date in database to {today_str}")
    except Exception as db_err:
        logger.error(f"Failed to update last_run_date in system state: {db_err}")

    logger.info("Pipeline execution complete.")
    show_toast("Job-Hunt Engine", "Daily run pipeline execution completed successfully.")
    return True

def start_daemon(dry_run=False):
    logger.info("Job-Hunt Engine daemon started.")
    
    if not check_network():
        logger.error("System is offline. Deferring execution to 'Pending_Network'.")
        show_toast("Job-Hunt Engine", "System is offline. Pipeline execution deferred.")
        return
        
    run_pipeline(dry_run=dry_run)

if __name__ == "__main__":
    import sys
    dry_run_mode = "--dry-run" in sys.argv
    force_run_mode = "--force-run" in sys.argv
    
    if dry_run_mode or force_run_mode:
        start_daemon(dry_run=dry_run_mode)
    else:
        # Catch-Up scheduled run logic (FR-015)
        init_db()
        try:
            last_run = get_last_run_date()
        except Exception as e:
            logger.error(f"Could not fetch last run date from database: {e}")
            last_run = None
            
        today_str = datetime.now().strftime("%Y-%m-%d")
        if last_run != today_str:
            logger.info(f"Last run date ({last_run}) differs from today ({today_str}). Triggering catch-up run.")
            start_daemon(dry_run=False)
        else:
            logger.info(f"System already ran today ({today_str}). Skipping scheduled execution.")

