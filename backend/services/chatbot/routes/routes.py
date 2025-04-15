from fastapi import APIRouter, HTTPException, status,Depends
from fastapi.responses import StreamingResponse
import torch
import logging
from core.chatbot import ChatBot  # Import chatbot logic
from core.schema.schemas import Item  # Import the schema
from verify_main import verify_token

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

@api_appChat.post("/chatbot/query")
async def chatbot_query(item: Item, user = Depends(verify_token)):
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


