import os
import time
import logging
import json
from datetime import datetime
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaInMemoryUpload
import base64
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)

SCOPES = ['https://www.googleapis.com/auth/drive.file', 'https://www.googleapis.com/auth/gmail.send']
TOKEN_PATH = 'config/token.json'
CREDENTIALS_PATH = 'config/credentials.json'

def get_google_credentials():
    """US5 (T018): Headless OAuth2 setup."""
    creds = None
    if os.path.exists(TOKEN_PATH):
        try:
            creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
        except Exception as e:
            logger.error(f"Failed to load credentials from token.json: {e}")
            
    if not creds or not creds.valid:
        try:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
                with open(TOKEN_PATH, 'w') as token:
                    token.write(creds.to_json())
            else:
                if not os.path.exists(CREDENTIALS_PATH):
                    logger.warning(f"Missing {CREDENTIALS_PATH}. Headless OAuth2 unavailable, using dry-run mode.")
                    return None
                flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
                creds = flow.run_local_server(port=0)
                with open(TOKEN_PATH, 'w') as token:
                    token.write(creds.to_json())
        except Exception as e:
            logger.error(f"OAuth2 authentication failed: {e}")
            return None
    return creds

def upload_documents(documents, dry_run=False):
    """US5 (T019): Upload documents sequentially with 2-second throttling."""
    creds = None if dry_run else get_google_credentials()
    
    # Check if we should use dry-run mode
    if dry_run or not creds:
        logger.info("Drive Client operating in DRY-RUN mode. Routing files to local mock drive.")
        mock_dir = os.path.join("data", "mock_drive", "Job_Applications", datetime.now().strftime("%Y-%m-%d"))
        os.makedirs(mock_dir, exist_ok=True)
        
        uploaded_links = {}
        for doc in documents:
            file_path = os.path.join(mock_dir, doc['name'])
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(doc['content'])
                logger.info(f"[DRY-RUN] Saved local document: {file_path}")
                # Use a local file URI as the drive link
                abs_path = os.path.abspath(file_path).replace("\\", "/")
                uploaded_links[doc['name']] = f"file:///{abs_path}"
            except Exception as e:
                logger.error(f"Failed to write mock file {file_path}: {e}")
                
            time.sleep(2)  # 2-second throttling delay per FR-024
            
        return uploaded_links

    try:
        drive_service = build('drive', 'v3', credentials=creds)
        uploaded_links = {}

        def find_or_create_folder(service, folder_name, parent_id=None):
            """Helper to query folder existence or create it under parent_id."""
            query = f"name = '{folder_name}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
            if parent_id:
                query += f" and '{parent_id}' in parents"
            else:
                query += " and 'root' in parents"
            results = service.files().list(q=query, fields="files(id)").execute()
            files = results.get('files', [])
            if files:
                return files[0]['id']
            
            # Create the folder
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            if parent_id:
                file_metadata['parents'] = [parent_id]
                
            folder = service.files().create(body=file_metadata, fields='id').execute()
            return folder.get('id')
        
        # 1. Resolve parent "Job Applications" folder
        root_folder_id = find_or_create_folder(drive_service, "Job Applications")
        
        # 2. Resolve daily subfolder inside "Job Applications"
        daily_folder_name = datetime.now().strftime("%Y-%m-%d")
        folder_id = find_or_create_folder(drive_service, daily_folder_name, root_folder_id)
        
        logger.info(f"Using Google Drive folder: 'Job Applications/{daily_folder_name}' (ID: {folder_id})")
        
        for doc in documents:
            logger.info(f"Uploading {doc['name']} to Google Drive...")
            time.sleep(2)  # 2-second throttling delay per FR-024
            
            file_metadata = {
                'name': doc['name'],
                'parents': [folder_id]
            }
            media = MediaInMemoryUpload(doc['content'].encode('utf-8'), mimetype='text/markdown', resumable=True)
            uploaded_file = drive_service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,webViewLink'
            ).execute()
            
            link = uploaded_file.get('webViewLink')
            uploaded_links[doc['name']] = link
            logger.info(f"Successfully uploaded {doc['name']}. Link: {link}")
            
        return uploaded_links
    except Exception as e:
        logger.error(f"Google Drive upload failed: {e}. Falling back to local mock sync.")
        return upload_documents(documents, dry_run=True)

def send_digest_email(jobs_processed, drive_links, dry_run=False, failed_urls=None, ingestion_error=None):
    """
    US5 (T020): Digest email compilation and dispatch.
    Uses high-contrast, theme-resilient HTML with inline styles to enhance readability.
    """
    # 1. Build theme-resilient HTML content with inline styles for dark/light mode compatibility
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Job-Hunt Engine Daily Digest</title>
    <style>
        /* Force styling overrides for clients that support the <style> block */
        body {{
            background-color: #f1f5f9 !important;
            color: #0f172a !important;
        }}
        .container {{
            background-color: #ffffff !important;
            color: #0f172a !important;
        }}
        th {{
            background-color: #f8fafc !important;
            color: #0284c7 !important;
        }}
        td {{
            color: #334155 !important;
        }}
        .job-card {{
            background-color: #f8fafc !important;
            color: #334155 !important;
        }}
        .job-card.skipped {{
            background-color: #f8fafc !important;
            color: #64748b !important;
        }}
        .badge-tailored {{ background-color: #10b981 !important; color: #ffffff !important; }}
        .badge-skipped {{ background-color: #94a3b8 !important; color: #ffffff !important; }}
        .badge-pending {{ background-color: #0284c7 !important; color: #ffffff !important; }}
    </style>
</head>
<body style="font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f1f5f9; color: #0f172a; margin: 0; padding: 20px; -webkit-text-size-adjust: 100%; -ms-text-size-adjust: 100%;">
    <div class="container" style="max-width: 800px; margin: 0 auto; background-color: #ffffff; border-radius: 8px; padding: 30px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03); border: 1px solid #e2e8f0;">
        <h1 style="color: #0284c7; font-size: 24px; margin-top: 0; border-bottom: 2px solid #e2e8f0; padding-bottom: 10px;">Job-Hunt Engine Daily Digest</h1>
    """
    
    # Ingestion Error Warning
    if ingestion_error:
        html_content += f"""
        <div class="banner" style="background-color: #ef4444; color: #ffffff; padding: 12px; border-radius: 6px; margin-bottom: 20px; font-weight: bold; font-size: 14px;">
            ⚠️ INGESTION INTERRUPTED: {ingestion_error}
        </div>
        """
        
    # Table summary
    html_content += """
        <h3 style="color: #0f172a; margin-top: 20px; margin-bottom: 10px; font-size: 18px;">Summary Table</h3>
        <table style="width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 14px;">
            <thead>
                <tr style="border-bottom: 2px solid #e2e8f0;">
                    <th style="background-color: #f8fafc; color: #0284c7; text-align: left; padding: 12px; font-weight: bold; border-bottom: 2px solid #e2e8f0;">Job Title</th>
                    <th style="background-color: #f8fafc; color: #0284c7; text-align: left; padding: 12px; font-weight: bold; border-bottom: 2px solid #e2e8f0;">Company</th>
                    <th style="background-color: #f8fafc; color: #0284c7; text-align: left; padding: 12px; font-weight: bold; border-bottom: 2px solid #e2e8f0;">Location</th>
                    <th style="background-color: #f8fafc; color: #0284c7; text-align: left; padding: 12px; font-weight: bold; border-bottom: 2px solid #e2e8f0;">Salary</th>
                    <th style="background-color: #f8fafc; color: #0284c7; text-align: left; padding: 12px; font-weight: bold; border-bottom: 2px solid #e2e8f0;">Status</th>
                    <th style="background-color: #f8fafc; color: #0284c7; text-align: left; padding: 12px; font-weight: bold; border-bottom: 2px solid #e2e8f0;">Documents</th>
                </tr>
            </thead>
            <tbody>
    """
    
    if not jobs_processed:
        html_content += """
                <tr>
                    <td colspan="6" style="text-align: center; padding: 16px; border-bottom: 1px solid #e2e8f0; color: #64748b;">No jobs processed today.</td>
                </tr>
        """
    else:
        for job in jobs_processed:
            title = job.get('title')
            company = job.get('company')
            loc = job.get('location_type') or 'N/A'
            sal = job.get('salary') or 'N/A'
            status = job.get('status')
            
            # Badge selection
            if status == 'Tailored':
                status_badge = '<span class="badge badge-tailored" style="display: inline-block; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; background-color: #10b981; color: #ffffff;">Tailored</span>'
            elif status == 'Skipped_Unmatched_Criteria':
                status_badge = '<span class="badge badge-skipped" style="display: inline-block; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; background-color: #94a3b8; color: #ffffff;">Skipped (Mismatch)</span>'
            else:
                status_badge = f'<span class="badge badge-pending" style="display: inline-block; padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; background-color: #0284c7; color: #ffffff;">{status}</span>'
                
            # Links to resumes/cover letters
            doc_links_str = ""
            resume_name = f"{company.replace(' ', '_')}_{title.replace(' ', '_')}_Resume.md"
            cl_name = f"{company.replace(' ', '_')}_{title.replace(' ', '_')}_Cover_Letter.md"
            
            if resume_name in drive_links:
                doc_links_str += f'<a href="{drive_links[resume_name]}" target="_blank" style="color: #0284c7; text-decoration: none; font-weight: 500;">Resume</a>'
            if cl_name in drive_links:
                if doc_links_str:
                    doc_links_str += " | "
                doc_links_str += f'<a href="{drive_links[cl_name]}" target="_blank" style="color: #0284c7; text-decoration: none; font-weight: 500;">Cover Letter</a>'
                
            if not doc_links_str:
                doc_links_str = "None"
                
            html_content += f"""
                <tr style="border-bottom: 1px solid #f1f5f9;">
                    <td style="padding: 12px; border-bottom: 1px solid #f1f5f9; color: #334155; font-weight: 600;">{title}</td>
                    <td style="padding: 12px; border-bottom: 1px solid #f1f5f9; color: #334155;">{company}</td>
                    <td style="padding: 12px; border-bottom: 1px solid #f1f5f9; color: #334155;">{loc}</td>
                    <td style="padding: 12px; border-bottom: 1px solid #f1f5f9; color: #334155;">{sal}</td>
                    <td style="padding: 12px; border-bottom: 1px solid #f1f5f9; color: #334155;">{status_badge}</td>
                    <td style="padding: 12px; border-bottom: 1px solid #f1f5f9; color: #334155;">{doc_links_str}</td>
                </tr>
            """
            
    html_content += """
            </tbody>
        </table>
    """
    
    # Failed Intercepts Section
    if failed_urls:
        html_content += """
        <div class="warn-banner" style="background-color: #f59e0b; color: #ffffff; padding: 12px; border-radius: 6px; margin-top: 20px; margin-bottom: 10px; font-weight: bold; font-size: 14px;">
            ⚠️ Failed Manual Extractions
        </div>
        <ul style="margin: 0; padding-left: 20px; color: #334155; font-size: 14px;">
        """
        for url in failed_urls:
            html_content += f"<li style='margin-bottom: 5px;'><a href='{url}' target='_blank' style='color: #0284c7; text-decoration: none;'>{url}</a></li>"
        html_content += "</ul>"
        
    # Match Justifications
    if jobs_processed:
        html_content += '<div class="job-details" style="margin-top: 30px;"><h3 style="color: #0f172a; margin-top: 0; margin-bottom: 15px; font-size: 18px;">Match Details & Justifications</h3>'
        for job in jobs_processed:
            title = job.get('title')
            company = job.get('company')
            status = job.get('status')
            desc = job.get('description', '')
            
            if status == 'Skipped_Unmatched_Criteria':
                html_content += f"""
            <div class="job-card skipped" style="background-color: #f8fafc; border-left: 4px solid #94a3b8; padding: 16px; border-radius: 6px; margin-bottom: 15px; border-top: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0; border-bottom: 1px solid #e2e8f0; color: #64748b; font-size: 14px;">
                <h4 style="color: #64748b; margin-top: 0; margin-bottom: 8px; font-size: 15px;">{title} at {company} (SKIPPED)</h4>
                <p style="margin: 0;">Reason: Job requirements did not match criteria.</p>
            </div>
                """
            else:
                html_content += f"""
            <div class="job-card" style="background-color: #f8fafc; border-left: 4px solid #0284c7; padding: 16px; border-radius: 6px; margin-bottom: 15px; border-top: 1px solid #e2e8f0; border-right: 1px solid #e2e8f0; border-bottom: 1px solid #e2e8f0; color: #334155; font-size: 14px;">
                <h4 style="color: #0f172a; margin-top: 0; margin-bottom: 8px; font-size: 15px;">{title} at {company} (TAILORED)</h4>
                <p style="margin: 0 0 8px 0;"><strong>URL:</strong> <a href="{job.get('source_url')}" target="_blank" style="color: #0284c7; text-decoration: none;">{job.get('source_url')}</a></p>
                <p style="margin: 0;"><strong>Description Snippet:</strong> {desc[:300]}...</p>
            </div>
                """
        html_content += '</div>'
        
    html_content += f"""
        <div class="footer" style="margin-top: 40px; font-size: 12px; color: #64748b; text-align: center; border-top: 1px solid #e2e8f0; padding-top: 20px;">
            Job-Hunt Engine Daemon &bull; Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>
</body>
</html>
"""
    
    # 2. Send email
    creds = None if dry_run else get_google_credentials()
    if dry_run or not creds:
        logger.info("Email Client operating in DRY-RUN mode. Dumping HTML digest locally.")
        os.makedirs("data", exist_ok=True)
        debug_file = os.path.join("data", "digest_email_debug.html")
        try:
            with open(debug_file, "w", encoding="utf-8") as f:
                f.write(html_content)
            logger.info(f"[DRY-RUN] HTML Email Digest written to: {os.path.abspath(debug_file)}")
        except Exception as e:
            logger.error(f"Failed to dump debug HTML email: {e}")
        return
        
    try:
        gmail_service = build('gmail', 'v1', credentials=creds)
        
        # Load user profile to get target email
        target_email = "benjaminsz.work@gmail.com"
        try:
            with open("config/master_profile.json", "r", encoding="utf-8") as f:
                profile = json.load(f)
                target_email = profile.get("personal_info", {}).get("contact", {}).get("email", target_email)
        except Exception as profile_err:
            logger.error(f"Could not load master profile for target email: {profile_err}")
            
        message = MIMEText(html_content, 'html')
        message['to'] = target_email
        message['subject'] = f"Job-Hunt Engine Daily Digest - {datetime.now().strftime('%Y-%m-%d')}"
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        gmail_service.users().messages().send(userId='me', body={'raw': raw_message}).execute()
        logger.info(f"Daily digest email successfully sent to {target_email}.")
    except Exception as e:
        logger.error(f"Failed to send email via Gmail API: {e}. Dumping HTML digest locally.")
        # Fallback dump
        os.makedirs("data", exist_ok=True)
        debug_file = os.path.join("data", "digest_email_debug.html")
        with open(debug_file, "w", encoding="utf-8") as f:
            f.write(html_content)

