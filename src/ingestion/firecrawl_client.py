import os
import json
import logging
import time
from firecrawl import FirecrawlApp

logger = logging.getLogger(__name__)

SCHEMA_PATH = "specs/001-job-hunt-engine/contracts/ingestion_schema.json"

def get_schema():
    with open(SCHEMA_PATH, 'r') as f:
        return json.load(f)

def extract_job_data(url, max_retries=3):
    """
    Extracts structured JSON from a job board URL using Firecrawl API.
    Implements 3-tier exponential backoff per FR-013.
    """
    api_key = os.environ.get('FIRECRAWL_API_KEY')
    if not api_key:
        logger.critical("Auth_Token_Expired: Firecrawl API key is missing.")
        return 'Auth_Token_Expired'
        
    app = FirecrawlApp(api_key=api_key)
    schema = get_schema()
    
    for attempt in range(1, max_retries + 1):
        try:
            response = app.v1.scrape_url(
                url,
                formats=['extract'],
                extract={
                    'schema': schema
                }
            )

            
            if response:
                if isinstance(response, dict):
                    return response.get('extract')
                else:
                    return getattr(response, 'extract', None)
                
            logger.error("Extraction failed: Schema not satisfied.")
            return None

            
        except Exception as e:
            error_str = str(e).lower()
            if "unauthorized" in error_str or "401" in error_str:
                logger.critical("Auth_Token_Expired: Firecrawl token is invalid or unauthorized (FR-025).")
                return 'Auth_Token_Expired'
                
            logger.error(f"Firecrawl API error on attempt {attempt}: {e}")
            if attempt < max_retries:
                delay = 2 ** attempt  # Exponential backoff: 2s, 4s, 8s
                logger.warning(f"Retrying in {delay} seconds...")
                time.sleep(delay)
                
    return None
