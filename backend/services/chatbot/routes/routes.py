import json
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.responses import StreamingResponse, FileResponse
import torch
import logging

from pathlib import Path
# from core.chatbot import ChatBot  # Import chatbot logic
from core.chat_conversional import ChatBot
from core.schema.schemas import Item ,FileRequest ,KeywordRequest# Import the schema
from typing import Optional
from config.config import chatbotSettings
#from verify_main import verify_token
from multiprocessing import Process, Manager, set_start_method
from core.google_spider import GoogleSearchSpider
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
import asyncio 
from verify_main import verify_token
# Create an API router for chatbot endpoints
api_appChat = APIRouter()
chatbot = ChatBot()  # Initialize chatbot instance for handling queries0000

def remove_prefix_if_present(module: str) -> str:
    """
    Remove leading slash from module name if present.
    
    Args:
        module (str): The module identifier that might contain a leading slash
        
    Returns:
        str: Module identifier with leading slash removed
    """
    return module.lstrip("/")
def run_scrapy_spider(keyword: str, shared_list):
    try:
        process = CrawlerProcess(get_project_settings())
        process.crawl(GoogleSearchSpider, keyword=keyword, results_list=shared_list)
        process.start()
    except Exception as e:
        print(f"Error in Scrapy process: {e}")

@api_appChat.post("/chatbot/query")
async def chatbot_query(item: Item , user = Depends(verify_token)) :
    """
    Rest Service endpoint for querying the LLM with a module-specific question.
    
    This endpoint processes user questions, adds a question mark if missing,
    and streams the LLM's response back to the client.
    
    Args:
        item (Item): Request object containing question, profile, and module information
        
    Returns:
        StreamingResponse: A streaming response object that yields partial answers as they're generated
        
    Raises:
        HTTPException: If an error occurs during processing
    """
    # Clear GPU memory before processing
    torch.cuda.empty_cache()
    try:
        query_qn = item.question.strip()
        if not query_qn.endswith("?"):
            query_qn += "?"

        user_access_token = user['access_token']
        user_id = user['user_id']
        print(user_access_token , user_id)

        chatbot_response_gen = chatbot.updated_llm_ans(
            module=item.module,
            query=query_qn,
            regenerate=False,
            profile=item.profile,
            user_id=user_id,
            access_token = user_access_token,
            user_session_id=item.session_id
        )
         # Clear GPU memory after processing
        torch.cuda.empty_cache()
    

        return StreamingResponse(chatbot_response_gen, media_type="text/event-stream")
    
    except Exception as ex:
        logging.error(str(ex), exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to query from AI"
        )
   
   

@api_appChat.post("/chatbot/file")
async def get_file_by_name(request: FileRequest):
    """
    Endpoint to search for and return a file by name recursively.
    Supports .pdf, .xlsx, and .docx file types.
    
    Args:
        request (FileRequest): JSON payload with filename
        
    Returns:
        FileResponse: The found file
        
    Raises:
        HTTPException: 404 if file not found
    """
    SEARCH_BASE_PATH = Path(chatbotSettings.PDFS_FOLDER)
    filename = request.filename

    # Validate file extension
    if not filename.lower().endswith(('.pdf', '.xlsx', '.docx')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only .pdf, .xlsx, and .docx files are supported"
        )
    
    # Search recursively for the file
    for file_path in SEARCH_BASE_PATH.rglob(filename):
        if file_path.is_file():
            return FileResponse(file_path)
    
    # If file not found
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"File '{filename}' not found in search path"
    )



@api_appChat.post("/chatbot/scrape" )
async def scrape_keyword(request: KeywordRequest ,user = Depends(verify_token)):
    keyword = request.keyword
    session_id = request.session_id

    with Manager() as manager:
        results = manager.list()
        p = Process(target=run_scrapy_spider, args=(keyword, results))
        p.start()
        p.join()

        parsed_results = list(results)

        user_access_token = user['access_token']
        user_id = user['user_id']
        print(user_access_token ,user_id)

        if not parsed_results:
            return StreamingResponse(
                chatbot.generate_response(
                    query=keyword,
                    regenerate=False,
                    profile=None,
                    user_id=user_id,
                    session_id=session_id,
                    access_token=user_access_token,
                    source="None"
                ),
                media_type="application/json"
            )

        # Get only the source (no prompt)
        source = chatbot.build_prompt_and_source(parsed_results)

        return StreamingResponse(
            chatbot.generate_response(
                query=keyword,
                regenerate=False,
                profile=None,
                user_id=user_id,
                session_id=session_id,
                access_token=user_access_token,
                source=source
            ),
            media_type="application/json"
        )
