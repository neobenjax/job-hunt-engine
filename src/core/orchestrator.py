import time
import subprocess
import logging
import sys
import os

# Add parent directory to sys.path if not running from src
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ingestion.firecrawl_client import extract_job_data
from core.database import generate_job_hash, check_job_match, save_job
from core.config import MASTER_PROFILE_PATH
import json

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_network(max_attempts=5, delay=10):
    """5-tier network ping loop at 10-second intervals per FR-027."""
    for attempt in range(1, max_attempts + 1):
        try:
            output = subprocess.run(["ping", "-n", "1", "8.8.8.8"], capture_output=True, text=True)
            if output.returncode == 0:
                return True
        except Exception as e:
            logger.error(f"Ping error: {e}")
            
        logger.warning(f"Network ping failed (Attempt {attempt}/{max_attempts}). Retrying in {delay} seconds...")
        if attempt < max_attempts:
            time.sleep(delay)
            
    return False

def discover_job(url, master_profile):
    """US1 Discovery Flow & US3 Deduplication"""
    logger.info(f"Discovering job from {url}")
    job_data = extract_job_data(url)
    
    if job_data == 'Auth_Token_Expired':
        return False
        
    if not job_data:
        logger.warning(f"Could not extract job data from {url}")
        return False
        
    job_hash = generate_job_hash(job_data['company'], job_data['title'])
    status = check_job_match(job_data, master_profile)
    
    saved = save_job(
        job_hash=job_hash,
        title=job_data['title'],
        company=job_data['company'],
        description=job_data['description'],
        source_url=url,
        location_type=job_data.get('location_type'),
        salary=job_data.get('salary'),
        status=status
    )
    
    if saved:
        if status == 'Skipped_Unmatched_Criteria':
            logger.info(f"Saved (Skipped due to mismatch): {job_data['title']} at {job_data['company']}")
        else:
            logger.info(f"Saved new job for tailoring: {job_data['title']} at {job_data['company']}")
    else:
        logger.info(f"Duplicate job discarded: {job_data['title']} at {job_data['company']}")
        
    return saved

def process_intercept_file():
    """US2: Manual Job Interception & Desktop Alert."""
    intercept_path = "intercept.txt"
    if not os.path.exists(intercept_path):
        return []
        
    try:
        with open(intercept_path, "r", encoding="utf-8") as f:
            urls = [line.strip() for line in f.readlines() if line.strip() and line.strip().startswith("http")]
    except Exception as e:
        logger.error(f"Failed to read {intercept_path}: {e}")
        return []
        
    if urls:
        logger.info(f"Intercepted {len(urls)} manual URLs.")
        try:
            from win10toast import ToastNotifier
            toaster = ToastNotifier()
            toaster.show_toast("Job-Hunt Engine", f"Claimed {len(urls)} intercepted URLs.", duration=3, threaded=True)
        except ImportError:
            logger.warning("win10toast not installed, skipping desktop alert.")
            
        # Clear file automatically to claim ownership
        with open(intercept_path, "w", encoding="utf-8") as f:
            f.write("")
            
    return urls

def run_pipeline():
    logger.info("Starting pipeline execution...")
    try:
        with open(MASTER_PROFILE_PATH, 'r', encoding='utf-8') as f:
            master_profile = json.load(f)
    except:
        master_profile = {}
        
    # Process intercepted URLs first
    intercepted_urls = process_intercept_file()
    for url in intercepted_urls:
        discover_job(url, master_profile)
        
    # Example execution (placeholder for automated discovery arrays)
    # discover_job("https://example.com/job/123", master_profile)
    pass

def start_daemon():
    logger.info("Job-Hunt Engine daemon started.")
    
    if not check_network():
        logger.error("System is offline. Deferring execution to 'Pending_Network'.")
        # TODO: Trigger desktop notification
        return
        
    run_pipeline()

if __name__ == "__main__":
    import sys
    if "--force-run" in sys.argv:
        start_daemon()
    else:
        # TODO: Scheduler setup logic
        pass
