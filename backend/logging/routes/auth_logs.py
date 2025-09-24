import logging
import os
from datetime import datetime, timedelta
from fastapi import APIRouter, Header
from logging.handlers import RotatingFileHandler
from typing import Optional

# Ensure logs directory exists
LOG_DIR = "logs/auth_logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Get current date
current_date = datetime.now()
month_year_format = current_date.strftime("%Y_%m")
log_filename = f"{LOG_DIR}/login_logout_logs_{month_year_format}.log"

# Rolling last 30 days log file
last_30_days_log = f"{LOG_DIR}/login_logout_logs_last_30_days.log"

# Configure Logging
monthly_handler = RotatingFileHandler(log_filename, maxBytes=5 * 1024 * 1024, backupCount=3)
last_30_days_handler = RotatingFileHandler(last_30_days_log, maxBytes=10 * 1024 * 1024, backupCount=5)

formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
monthly_handler.setFormatter(formatter)
last_30_days_handler.setFormatter(formatter)

logger = logging.getLogger("AuthLogger")
logger.setLevel(logging.INFO)

# Avoid adding duplicate handlers if already configured
if not logger.hasHandlers():
    logger.addHandler(monthly_handler)
    logger.addHandler(last_30_days_handler)

router = APIRouter()

# Placeholder for future use
# active_users = {}
# INACTIVITY_THRESHOLD = timedelta(minutes=30)

def cleanup_old_logs():
    """Deletes logs older than one year for the same month."""
    last_year = (current_date - timedelta(days=365)).strftime("%Y_%m")
    old_log_filename = f"{LOG_DIR}/login_logout_logs_{last_year}.log"

    if os.path.exists(old_log_filename):
        os.remove(old_log_filename)
        logger.info(f"Deleted old log file: {old_log_filename}")

# Run cleanup at startup
cleanup_old_logs()

@router.get("/api/logging/auth_logs")
def user_action(action: str,
        x_user_id: Optional[str] = Header(None),
    ):
    user_details = x_user_id
    # user_email = user_details.get("email")
    current_time = datetime.now()
    log_message = f"{action} | User_email: {user_details}, Time: {current_time.strftime('%Y-%m-%d %H:%M:%S')}"
    print("logged message", log_message)
    logger.info(log_message)
    return {"status": "logged", "action": action}
