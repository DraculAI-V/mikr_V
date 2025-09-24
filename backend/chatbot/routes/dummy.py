from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pathlib import Path

app = FastAPI()

# CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace with specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dummy API router
dummy_api = APIRouter()

@dummy_api.get("/scraped")
async def get_scraped_dummy():
    return JSONResponse({
        "source": "scraping",
        "message": "This is a dummy response from scraped data."
    })

@dummy_api.get("/query")
async def get_llm_dummy():
    return JSONResponse({
        "source": "llm",
        "message": "This is a dummy LLM-generated response."
    })

@dummy_api.get("/file")
async def get_dummy_file():
    dummy_file_path = Path("./static/sample.pdf")  # Replace with actual file path
    if not dummy_file_path.exists():
        raise HTTPException(status_code=404, detail="Dummy file not found.")
    return FileResponse(dummy_file_path, media_type='application/pdf', filename="sample.pdf")

# Mount the dummy API router
app.include_router(dummy_api, prefix="/api/chatbot")
