# Import necessary libraries
from fastapi import FastAPI
from routes.routes import api_appChat
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from config.config import settings

# Create FastAPI instance with metadata for documentation
app = FastAPI(
    title="Chatbot Service API",
    description="API endpoints for interacting with the chatbot service",
    version="1.0.0"
)

# Include the API routes defined in routes.py
app.include_router(
    api_appChat,
    prefix="/api"
)
# Add CORS middleware to allow cross-origin requests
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

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )