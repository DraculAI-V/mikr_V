import uvicorn
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from beanie import init_beanie
from contextlib import asynccontextmanager

from model.models import Profiles, Modules, ChatResponse
from config.config import database,settings
from core.dependencies import initialize as database_initialize
from routes.routes import router as question_routes

@asynccontextmanager
async def lifespan(app : FastAPI):
    try:
        print("inside")
        await init_beanie(
        database=database,
        document_models=[
                Modules,
                Profiles,
                ChatResponse
            ]
        )
        print("MongoDB Initialized successfully")
        logging.info("MongoDB Initialized successfully")
        
    except Exception as e:
        # logging.critical("MongoDB Initialization failed:\n",Exception)
        logging.critical("MongoDB Initialization failed: %s", str(e))

    
    await database_initialize()
    print(database)
    logging.info("Server Started")

    yield
    
    logging.info("Server ShutDown")

app = FastAPI(
    debug=True,
    title="Admin service",
    version="0.0.1",
    redirect_slashes=True,
    lifespan=lifespan,
    docs_url="/docs", 
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins = ['*'],  # Allow requests from all origins
    allow_credentials=True,  # Allow credentials (cookies, authorization headers)
    allow_methods=['GET','POST','OPTIONS'],  # Allowed HTTP methods
    # Alternative: allow all headers with: allow_headers=['*']
    allow_headers=[  # List of allowed HTTP request headers
                   'Cache-Control',
                   'Content-Language',
                   'Content-Length',
                   'Content-Type',
                   'Expires',
                   'Last-Modified',
                   'Pragma',
                   'Authorization'
                ])

app.include_router( 
    question_routes,
    prefix="/api/question",
    tags=["Users_questions"]
)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    ) 
