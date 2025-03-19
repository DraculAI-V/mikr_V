import logging
import os
from datetime import datetime, timedelta
from logging.handlers import RotatingFileHandler
from fastapi import APIRouter, HTTPException

# Create logs directory if not exists
LOG_DIR = "logs/dms"
os.makedirs(LOG_DIR, exist_ok=True)

# Get current date
current_date = datetime.now()
month_year_format = current_date.strftime("%Y_%m")  # Example: "2024_03"
log_filename = f"{LOG_DIR}/dms_logs_{month_year_format}.log"

# Rolling last 30 days log file
last_30_days_log = f"{LOG_DIR}/dms_logs_last_30_days.log"

# Configure Monthly Logging
monthly_handler = RotatingFileHandler(log_filename, maxBytes=5 * 1024 * 1024, backupCount=3)
monthly_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))

# Configure Last 30 Days Logging
last_30_days_handler = RotatingFileHandler(last_30_days_log, maxBytes=10 * 1024 * 1024, backupCount=5)
last_30_days_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))

# Setup Logger
logger = logging.getLogger("DBMSLogger")
logger.setLevel(logging.INFO)
logger.addHandler(monthly_handler)
logger.addHandler(last_30_days_handler)

app = APIRouter()

def cleanup_old_logs():
    """Deletes logs older than one year for the same month."""
    last_year = (current_date - timedelta(days=365)).strftime("%Y_%m")  # Example: "2023_03"
    old_log_filename = f"{LOG_DIR}/logs_{last_year}.log"

    if os.path.exists(old_log_filename):
        os.remove(old_log_filename)
        print(f"Deleted old log file: {old_log_filename}")

# Run cleanup at startup
cleanup_old_logs()

@app.get("/dms")
def read_dms(user_name: str, action: str,document_name:str, document_id):

    if action == "upload":
        log_message = f"{action} | User: {user_name} | Document_Name: {document_name} | Document_id: {document_id}"
        logger.info(log_message)

    elif action == "download":
        log_message = f"{action} | User: {user_name} | Document_Name: {document_name} | Document_id: {document_id}"
        logger.info(log_message)

    elif action == "delete":
        log_message = f"{action} | User: {user_name} | Document_Name: {document_name} | Document_id: {document_id}"
        logger.info(log_message)

    elif action == "upload_folder":
        log_message = f"{action} | User: {user_name} | Document_Name: {document_name} | Document_id: {document_id}"
        logger.info(log_message)

    elif action == "view":
        logger.info(f"{action} | User: {user_name} | Document_Name: {document_name} | Document_id: {document_id}")

    elif action == "modify":
        logger.info(f"{action} | User: {user_name} | Document_Name: {document_name} | Document_id: {document_id}")

    else:
        raise HTTPException(status_code=400, detail="Invalid action")

    return {"message": f"{action.capitalize()} action completed for {user_name}"}