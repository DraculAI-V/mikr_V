import json
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.responses import StreamingResponse, FileResponse
import torch
import logging

from pathlib import Path
from core.chatbot import ChatBot  # Import chatbot logic
from core.schema.schemas import Item ,FileRequest ,KeywordRequest# Import the schema
from typing import Optional
from config.config import chatbotSettings
#from verify_main import verify_token
from multiprocessing import Process, Manager, set_start_method
from core.google_spider import GoogleSearchSpider
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
import asyncio 
# Create an API router for chatbot endpoints
api_appChat = APIRouter()
chatbot = ChatBot()  # Initialize chatbot instance for handling queries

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
async def chatbot_query(item: Item):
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
        # Format the question (ensure it ends with a question mark)
        query_qn = item.question.strip()
        if not query_qn.endswith('?'):
            query_qn += '?'
        regenerate = False

        async def generate_answer(query_qn):
            """
            Inner async generator function that produces the streaming response.
            
            Args:
                query_qn (str): The formatted question
                
            Yields:
                str: Partial responses from the chatbot as they become available
            """
            # Log the profile and module being queried
            print(item.profile, item.module)
            
            # Get a response generator from the chatbot
            response_generator = chatbot.updated_llm_ans(item.module, query_qn, regenerate, item.profile)
            async def async_wrap(sync_gen):
                for item in sync_gen:
                    yield item
            # Yield each partial response as it's generated
            for partial_response in response_generator:
                if partial_response:
                    yield partial_response
                    await asyncio.sleep(0)
    except Exception as ex:
        # Log and handle any errors that occur
        logging.error(str(ex), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
            detail="Failed to query from AI"
        )

    # Clear GPU memory after processing
    torch.cuda.empty_cache()
    
    # Return the streaming response
    return StreamingResponse(generate_answer(query_qn), media_type="application/json")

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

@api_appChat.post("/chatbot/scrape")
async def scrape_keyword(request: KeywordRequest):
    keyword = request.keyword
    #user_query = request.query

    with Manager() as manager:
        results = manager.list()
        p = Process(target=run_scrapy_spider, args=(keyword, results))
        p.start()
        p.join()

        # Prepare the prompt from scraped data and user query
        parsed_results = list(results)

        if not parsed_results:
            prompt = "There was an error retrieving data from the internet. Please try again."
            source = "None"
        else:
            prompt, source = chatbot.build_prompt_and_source(parsed_results, keyword)

        return StreamingResponse(chatbot.scrape_llm_response(prompt, source), media_type="application/json")
