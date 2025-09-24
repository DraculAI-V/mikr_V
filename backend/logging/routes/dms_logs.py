import logging
import os
from datetime import datetime, timedelta
from logging.handlers import RotatingFileHandler
from fastapi import APIRouter, Header
from typing import Optional

# Setup
LOG_DIR = "logs/dms_logs"
os.makedirs(LOG_DIR, exist_ok=True)
current_date = datetime.now()
month_year_format = current_date.strftime("%Y_%m")

# Log file paths
log_filename = f"{LOG_DIR}/dms_logs_{month_year_format}.log"
last_30_days_log = f"{LOG_DIR}/dms_logs_last_30_days.log"

# Create logger
logger = logging.getLogger("DBMSLogger")
logger.setLevel(logging.INFO)

# Only add handlers if not already added
if not logger.hasHandlers():
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    monthly_handler = RotatingFileHandler(log_filename, maxBytes=5 * 1024 * 1024, backupCount=3)
    monthly_handler.setFormatter(formatter)

    last_30_days_handler = RotatingFileHandler(last_30_days_log, maxBytes=10 * 1024 * 1024, backupCount=5)
    last_30_days_handler.setFormatter(formatter)

    logger.addHandler(monthly_handler)
    logger.addHandler(last_30_days_handler)

# APIRouter
router = APIRouter()

def cleanup_old_logs():
    """Deletes logs older than one year for the same month."""
    last_year = (current_date - timedelta(days=365)).strftime("%Y_%m")
    old_log_filename = f"{LOG_DIR}/dms_logs_{last_year}.log"

    if os.path.exists(old_log_filename):
        os.remove(old_log_filename)
        logger.info(f"Deleted old log file: {old_log_filename}")

@router.get("/api/logging/dms_logs")
def log_dms_action(
    action: str,
    document_name: str,
    document_id: str,
    x_user_id: Optional[str] = Header(None)
) -> dict:
    # user_email = user.get("user", {}).get("email", "unknown")
    user_email= x_user_id
    timestamp = datetime.now().isoformat()
    log_message = (
        f"Time: {timestamp} | Action: {action} | User_email: {user_email} | "
        f"Document_Name: {document_name} | Document_id: {document_id}"
    )
    logger.info(log_message)
    return {"status": "logged", "message": log_message}

@router.get("/api/logging/meta_data")
def log_dms_metadata(
    action: str,
    document_name: str,
    document_id: str,
    updates: str,
    x_user_id: Optional[str] = Header(None)
) -> dict:
    # user_email = user.get("user", {}).get("email", "unknown")
    user_email= x_user_id
    timestamp = datetime.now().isoformat()
    log_message = (
        f"Time: {timestamp} | Action: {action} | User_email: {user_email} | "
        f"Document_Name: {document_name} | Document_id: {document_id} | Updates: {updates}"
    )
    logger.info(log_message)
    return {"status": "logged", "message": log_message}

# Run cleanup immediately (optionally move to app startup event)
cleanup_old_logs()
