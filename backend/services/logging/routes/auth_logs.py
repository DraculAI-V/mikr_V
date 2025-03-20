import logging
import os
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException
from logging.handlers import RotatingFileHandler


# Ensure logs directory exists
LOG_DIR = "logs/auth_logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Get current date
current_date = datetime.now()
month_year_format = current_date.strftime("%Y_%m")
log_filename = f"{LOG_DIR}/auth_logs_{month_year_format}.log"

# Rolling last 30 days log file
last_30_days_log = f"{LOG_DIR}/auth_logs_last_30_days.log"

# Configure Logging
monthly_handler = RotatingFileHandler(log_filename, maxBytes=5 * 1024 * 1024, backupCount=3)
last_30_days_handler = RotatingFileHandler(last_30_days_log, maxBytes=10 * 1024 * 1024, backupCount=5)

formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
monthly_handler.setFormatter(formatter)
last_30_days_handler.setFormatter(formatter)

logger = logging.getLogger("AuthLogger")
logger.setLevel(logging.INFO)
logger.addHandler(monthly_handler)
logger.addHandler(last_30_days_handler)

app = APIRouter()

active_users = {}
INACTIVITY_THRESHOLD = timedelta(minutes=30)

def cleanup_old_logs():
    """Deletes logs older than one year for the same month."""
    last_year = (current_date - timedelta(days=365)).strftime("%Y_%m")  # Example: "2023_03"
    old_log_filename = f"{LOG_DIR}/login_logout_logs_{last_year}.log"

    if os.path.exists(old_log_filename):
        os.remove(old_log_filename)
        print(f"Deleted old log file: {old_log_filename}")

# Run cleanup at startup
cleanup_old_logs()

@app.post("/user_action")
def user_action(user_name: str, action: str):
    current_time = datetime.now()

    if action == "login":
        if user_name in active_users:
            last_active = active_users[user_name]["last_active"]
            if (current_time - last_active) > INACTIVITY_THRESHOLD:
                logger.info(f"INACTIVE - User: {user_name}, Last Active: {last_active}")
        active_users[user_name] = {"login_time": current_time.strftime('%Y-%m-%d %H:%M:%S'), "last_active": current_time.strftime('%Y-%m-%d %H:%M:%S')}
        logger.info(f"LOGIN - User: {user_name}, Time: {current_time.strftime('%Y-%m-%d %H:%M:%S')}")

    elif action == "activity":
        if user_name not in active_users:
            raise HTTPException(status_code=400, detail="User not logged in")
        active_users[user_name]["last_active"] = current_time.strftime('%Y-%m-%d %H:%M:%S')
        logger.info(f"ACTIVE - User: {user_name}, Time: {current_time.strftime('%Y-%m-%d %H:%M:%S')}")

    elif action == "logout":
        if user_name not in active_users:
            raise HTTPException(status_code=400, detail="User not logged in")
        session = active_users.pop(user_name)
        logger.info(f"LOGOUT - User: {user_name}, Login: {session['login_time']}, Last Active: {session['last_active']}, Logout: {current_time.strftime('%Y-%m-%d %H:%M:%S')}")

    elif action == "forget":
        if user_name in active_users:
            raise HTTPException(status_code=400, detail="User is currently logged in")
        logger.info(f"FORGET - User: {user_name}, Time: {current_time.strftime('%Y-%m-%d %H:%M:%S')}")

    elif action == "reset":
        logger.info(f"RESET - User: {user_name}, Time: {current_time.strftime('%Y-%m-%d %H:%M:%S')}")

    else:
        raise HTTPException(status_code=400, detail="Invalid action")

    return {"message": f"{action.capitalize()} action completed for {user_name}"}


