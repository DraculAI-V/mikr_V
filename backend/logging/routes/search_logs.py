import logging
import os
from datetime import datetime, timedelta
from logging.handlers import RotatingFileHandler
from fastapi import APIRouter, Header
from typing import Optional

# Constants
LOG_DIR = "logs/search_logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Current date for log filenames
current_date = datetime.now()
month_year_format = current_date.strftime("%Y_%m")
log_filename = f"{LOG_DIR}/search_logs_{month_year_format}.log"
last_30_days_log = f"{LOG_DIR}/search_logs_last_30_days.log"

# Logger setup
logger = logging.getLogger("UserSearchLogger")
logger.setLevel(logging.INFO)

# Prevent duplicate handlers
if not logger.hasHandlers():
    # Monthly log handler
    monthly_handler = RotatingFileHandler(log_filename, maxBytes=5 * 1024 * 1024, backupCount=3)
    monthly_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))

    # 30-day rolling log handler
    last_30_days_handler = RotatingFileHandler(last_30_days_log, maxBytes=10 * 1024 * 1024, backupCount=5)
    last_30_days_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))

    logger.addHandler(monthly_handler)
    logger.addHandler(last_30_days_handler)

# Create router
router = APIRouter()

@router.get("/api/logging/search_logs")
def log_user_query(query: str, x_user_id: Optional[str] = Header(None),) -> dict:
    """Logs user search queries."""
    # user_email = user.get("user", {}).get("email", "unknown")
    user_email= x_user_id
    timestamp = datetime.now().isoformat()
    log_message = f"Time: {timestamp} | User: {user_email} | Query: {query}"
    logger.info(log_message)
    return {"status": "logged", "message": log_message}

def cleanup_old_logs():
    """Deletes logs older than one year for the same month."""
    last_year = (current_date - timedelta(days=365)).strftime("%Y_%m")
    old_log_filename = f"{LOG_DIR}/search_logs_{last_year}.log"

    if os.path.exists(old_log_filename):
        os.remove(old_log_filename)
        logger.info(f"Deleted old log file: {old_log_filename}")

# Run cleanup at module load (or switch to FastAPI startup event for app-wide usage)
cleanup_old_logs()
