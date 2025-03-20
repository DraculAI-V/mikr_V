import logging
import os
from datetime import datetime, timedelta
from fastapi import APIRouter
from logging.handlers import RotatingFileHandler

# Ensure logs directory exists
LOG_DIR = "logs/chatbot_logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Function to get the current month's log file
def get_monthly_log_file():
    return os.path.join(LOG_DIR, f"{datetime.now().strftime('%Y-%m')}chatbot.log")

# Log file for the last 30 days (rotational)
LAST_30_DAYS_LOG = os.path.join(LOG_DIR, "chatbot_last_30_days.log")

# Configure logging for the monthly log
monthly_log_handler = logging.FileHandler(get_monthly_log_file(), mode='a')
monthly_log_handler.setFormatter(logging.Formatter("%(levelname)s - User: %(message)s"))

# Configure logging for the last 30 days (5 MB max size, 30 backups)
rolling_log_handler = RotatingFileHandler(
    LAST_30_DAYS_LOG, maxBytes=5 * 1024 * 1024, backupCount=30
)
rolling_log_handler.setFormatter(logging.Formatter("%(levelname)s - User: %(message)s"))

# Create a logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(monthly_log_handler)
logger.addHandler(rolling_log_handler)

# FastAPI application
app = APIRouter()

@app.post("/chat")
def chatbot(user_name: str, query: str):
    log_message = f"{user_name} - Query: {query}"
    logger.info(log_message)
    return {"user": user_name, "query": query, "response": "Chatbot response here"}

# Deletion of old monthly logs (older than a year)
def delete_old_logs():
    current_year = datetime.now().year
    for file in os.listdir(LOG_DIR):
        if file.endswith(".log"):
            file_year_month = file.split(".")[0]
            try:
                file_date = datetime.strptime(file_year_month, "%Y-%m")
                if file_date < datetime.now() - timedelta(days=365):
                    os.remove(os.path.join(LOG_DIR, file))
                    print(f"Deleted old log file: {file}")
            except ValueError:
                pass

delete_old_logs()


