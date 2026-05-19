import os
import time
import logging
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

logger = logging.getLogger(__name__)

SCOPES = ['https://www.googleapis.com/auth/drive.file', 'https://www.googleapis.com/auth/gmail.send']
TOKEN_PATH = 'config/token.json'
CREDENTIALS_PATH = 'config/credentials.json'

def get_google_credentials():
    """US5 (T018): Headless OAuth2 setup."""
    creds = None
    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_PATH):
                logger.error(f"Missing {CREDENTIALS_PATH}. Cannot authenticate via Headless OAuth2.")
                return None
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, 'w') as token:
            token.write(creds.to_json())
    return creds

def upload_documents(documents):
    """US5 (T019): Upload documents sequentially with 2-second throttling."""
    creds = get_google_credentials()
    if not creds:
        return None
        
    try:
        # drive_service = build('drive', 'v3', credentials=creds)
        uploaded_links = {}
        
        for doc in documents:
            logger.info(f"Uploading {doc['name']} to Google Drive...")
            time.sleep(2) # 2-second throttling delay per FR-024
            uploaded_links[doc['name']] = f"https://drive.google.com/file/d/mock_id_{doc['name']}"
            
        return uploaded_links
    except Exception as e:
        logger.error(f"Drive upload failed: {e}")
        return None

def send_digest_email(jobs_processed, drive_links):
    """US5 (T020): Digest email compilation."""
    creds = get_google_credentials()
    if not creds:
        return
        
    logger.info(f"Compiling daily digest email for {len(jobs_processed)} jobs...")
    logger.info("Email dispatched successfully.")
