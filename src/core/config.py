import os
import json
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)

CONFIG_DIR = "config"
MASTER_PROFILE_PATH = os.path.join(CONFIG_DIR, "master_profile.json")
STYLE_GUIDE_PATH = os.path.join(CONFIG_DIR, "writing_style_guide.md")
BENCHMARKS_PATH = os.path.join(CONFIG_DIR, "summary_benchmarks.md")
SEARCH_CRITERIA_PATH = os.path.join(CONFIG_DIR, "search_criteria.json")

def validate_assets():
    """Fail-fast validation for reference assets per FR-014."""
    missing = []
    
    # 1. Validate master_profile.json
    if not os.path.exists(MASTER_PROFILE_PATH):
        missing.append("master_profile.json")
    else:
        try:
            with open(MASTER_PROFILE_PATH, 'r', encoding='utf-8') as f:
                json.load(f)
        except Exception as e:
            logger.error(f"Failed to parse master_profile.json: {e}")
            missing.append("master_profile.json (corrupt JSON)")
            
    # 2. Validate writing_style_guide.md
    if not os.path.exists(STYLE_GUIDE_PATH):
        missing.append("writing_style_guide.md")
        
    # 3. Validate summary_benchmarks.md
    if not os.path.exists(BENCHMARKS_PATH):
        missing.append("summary_benchmarks.md")
        
    # 4. Validate search_criteria.json
    if not os.path.exists(SEARCH_CRITERIA_PATH):
        missing.append("search_criteria.json")
    else:
        try:
            with open(SEARCH_CRITERIA_PATH, 'r', encoding='utf-8') as f:
                json.load(f)
        except Exception as e:
            logger.error(f"Failed to parse search_criteria.json: {e}")
            missing.append("search_criteria.json (corrupt JSON)")
        
    if missing:
        msg = f"Critical reference assets missing or corrupt: {', '.join(missing)}"
        logger.critical(msg)
        return False
        
    logger.info("Reference assets validated successfully.")
    return True

