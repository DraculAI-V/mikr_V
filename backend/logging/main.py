from fastapi import FastAPI
import os
import sys
import logging
from logging.handlers import RotatingFileHandler
import uvicorn
from config.config import settings

app = FastAPI(title="Logging Service")

# Setup Logging
LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
log_filename = os.path.join(LOG_DIR, "server.log")

logger = logging.getLogger("MainLogger")
logger.setLevel(logging.INFO)

# Create a Rotating File Handler
handler = RotatingFileHandler(log_filename, maxBytes=5 * 1024 * 1024, backupCount=3)
handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
logger.addHandler(handler)

# Ensure routes folder is accessible
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import and include routers
from routes.auth_logs import router as auth_logs    
from routes.chatbot_logs import router as chatbot_logs
from routes.dms_logs import router as dms_logs
from routes.search_logs import router as search_logs

app.include_router(auth_logs)
app.include_router(chatbot_logs)
app.include_router(dms_logs)
app.include_router(search_logs)

# Optional: log on startup using FastAPI's lifecycle event
# Entry point
if __name__ == "__main__":
    uvicorn.run(
        "main:app", 
        host=settings.HOST, 
        port=settings.PORT, 
        reload=settings.DEBUG
    )
    logger.info("Starting FastAPI server on port 8800...")
