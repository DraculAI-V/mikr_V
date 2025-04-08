import logging
import os
from datetime import datetime, timedelta
from fastapi import APIRouter,Depends
from logging.handlers import RotatingFileHandler
from verify_main import verify_token


# Ensure logs directory exists
LOG_DIR = "logs/chatbot_logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Get current date
current_date = datetime.now()
month_year_format = current_date.strftime("%Y_%m")
log_filename = f"{LOG_DIR}/chatbot_logs_{month_year_format}.log"

# Rolling last 30 days log file
last_30_days_log = f"{LOG_DIR}/chatbot_logs_last_30_days.log"

# Configure Logging
monthly_handler = RotatingFileHandler(log_filename, maxBytes=5 * 1024 * 1024, backupCount=3)
last_30_days_handler = RotatingFileHandler(last_30_days_log, maxBytes=10 * 1024 * 1024, backupCount=5)

formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
monthly_handler.setFormatter(formatter)
last_30_days_handler.setFormatter(formatter)

logger = logging.getLogger("ChatbotLogger")
logger.setLevel(logging.INFO)
logger.addHandler(monthly_handler)
logger.addHandler(last_30_days_handler)

router = APIRouter()

def cleanup_old_logs():
    """Deletes logs older than one year for the same month."""
    last_year = (current_date - timedelta(days=365)).strftime("%Y_%m")  # Example: "2023_03"
    old_log_filename = f"{LOG_DIR}/chatbot_logs_{last_year}.log"

    if os.path.exists(old_log_filename):
        os.remove(old_log_filename)
        print(f"Deleted old log file: {old_log_filename}")

# Run cleanup at startup
cleanup_old_logs()

@router.get("/api/logging/chatbot_logs")
def user_action(query: str,user_name = Depends(verify_token)):
    log_message = f"User: {user_name} | Query: {query} "
    logger.info(log_message)
