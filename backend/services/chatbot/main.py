from fastapi import FastAPI
from routes.routes import api_appChat

# Create FastAPI instance with a title
app = FastAPI(
    title="Chatbot Service API",
    description="API endpoints for interacting with the chatbot service",
    version="1.0.0"
)

# Include the routes
app.include_router(api_appChat)
