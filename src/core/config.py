import os
import json
import logging

logger = logging.getLogger(__name__)

CONFIG_DIR = "config"
MASTER_PROFILE_PATH = os.path.join(CONFIG_DIR, "master_profile.json")
STYLE_GUIDE_PATH = os.path.join(CONFIG_DIR, "writing_style_guide.md")
BENCHMARKS_PATH = os.path.join(CONFIG_DIR, "summary_benchmarks.md")

def validate_assets():
    """Fail-fast validation for reference assets per FR-014."""
    missing = []
    
    if not os.path.exists(MASTER_PROFILE_PATH):
        missing.append("master_profile.json")
    else:
        try:
            with open(MASTER_PROFILE_PATH, 'r', encoding='utf-8') as f:
                json.load(f)
        except Exception as e:
            logger.error(f"Failed to parse master_profile.json: {e}")
            missing.append("master_profile.json (corrupt JSON)")
            
    if not os.path.exists(STYLE_GUIDE_PATH):
        missing.append("writing_style_guide.md")
        
    if not os.path.exists(BENCHMARKS_PATH):
        missing.append("summary_benchmarks.md")
        
    if missing:
        msg = f"Critical reference assets missing or corrupt: {', '.join(missing)}"
        logger.critical(msg)
        # TODO: Dispatch emergency diagnostic email
        return False
        
    logger.info("Reference assets validated successfully.")
    return True
