import logging
import os
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from logging.handlers import RotatingFileHandler
from verify_main import verify_token

# Setup log directory
LOG_DIR = "logs/chatbot_logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Date for log naming
current_date = datetime.now()
month_year_format = current_date.strftime("%Y_%m")
log_filename = f"{LOG_DIR}/chatbot_logs_{month_year_format}.log"
last_30_days_log = f"{LOG_DIR}/chatbot_logs_last_30_days.log"

# Create logger
logger = logging.getLogger("ChatbotLogger")
logger.setLevel(logging.INFO)

# Avoid adding handlers multiple times
if not logger.hasHandlers():
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

    # Monthly handler
    monthly_handler = RotatingFileHandler(log_filename, maxBytes=5 * 1024 * 1024, backupCount=3)
    monthly_handler.setFormatter(formatter)

    # 30-day rolling handler
    last_30_days_handler = RotatingFileHandler(last_30_days_log, maxBytes=10 * 1024 * 1024, backupCount=5)
    last_30_days_handler.setFormatter(formatter)

    logger.addHandler(monthly_handler)
    logger.addHandler(last_30_days_handler)

# FastAPI router
router = APIRouter()

# Cleanup old logs
def cleanup_old_logs():
    last_year = (current_date - timedelta(days=365)).strftime("%Y_%m")
    old_log_filename = f"{LOG_DIR}/chatbot_logs_{last_year}.log"
    if os.path.exists(old_log_filename):
        os.remove(old_log_filename)
        print(f"Deleted old log file: {old_log_filename}")

cleanup_old_logs()

@router.get("/api/logging/chatbot_logs")
def user_action(query: str, user=Depends(verify_token)):
    user_email = user["user"].get("email")
    log_message = f"User: {user_email} | Query: {query}"
    logger.info(log_message)
    return {"status": "logged", "message": log_message}
