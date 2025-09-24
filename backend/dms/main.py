from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from beanie import init_beanie
from config import database
from core.model.models import MongoMetadata, FolderMetadata
import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
import uvicorn

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.dependencies import logger

@asynccontextmanager
async def lifespan(app : FastAPI):
    try:
        # print("inside")
        await init_beanie(
        database=database,
        document_models=[
                MongoMetadata,
                FolderMetadata
            ]
        )
        print("MongoDB Initialized successfully")
        logging.info("MongoDB Initialized successfully")
        
    except Exception as e:
        # logging.critical("MongoDB Initialization failed:\n",Exception)
        logging.critical("MongoDB Initialization failed: %s", str(e))

    
    # await database_initialize()
    # print(database)
    logging.info("Server Started")

    yield
    
    logging.info("Server ShutDown")

app = FastAPI(title="Document Management Service",lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


from routes.upload_routes import router as upload_router
from routes.folder_routes import router as folder_router
from routes.list_routes import router as list_router
from routes.search_routes import router as search_router
from routes.file_routes import router as file_router
from routes.metadata_routes import router as metadata_router
from routes.update_routes import router as update_router
from routes.sync_routes import router as sync_router
from routes.userAndPermission_routes import router as useandpermiss_router

app.include_router(upload_router)
app.include_router(folder_router)
app.include_router(file_router)
app.include_router(metadata_router)
app.include_router(update_router)
app.include_router(list_router)
app.include_router(sync_router)
app.include_router(search_router)
app.include_router(useandpermiss_router)

# if __name__ == "__main__":
#     logger.info("Starting FastAPI server on port 4990...")
#     uvicorn.run("main:app", host="0.0.0.0", port=4990, reload=True)