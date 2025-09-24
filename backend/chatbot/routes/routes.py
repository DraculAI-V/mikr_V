import json
import aiohttp
from fastapi import APIRouter, HTTPException, status, Depends, Header
from fastapi.responses import StreamingResponse, FileResponse
import torch
import sys
import logging

from pathlib import Path
from langchain.text_splitter import RecursiveCharacterTextSplitter
# from core.chatbot import ChatBot  # Import chatbot logic
from core.chat_conversional import ChatBot
from core.schema.schemas import Item ,FileRequest ,KeywordRequest , Cancel# Import the schema
from typing import Optional
from config.config import chatbotSettings
from multiprocessing import Process, Manager, set_start_method
#from core.google_spider import GoogleSearchSpider
#from scrapy.crawler import CrawlerProcess
#from scrapy.utils.project import get_project_settings
# import nest_asyncio
# nest_asyncio.apply()
# import asyncio 
from langchain_core.messages import HumanMessage
#sys.path.append("/media/ailab/DATA1/GitRepo/mikrProject/backend")
#from base.verify_main import verify_token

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
# def run_scrapy_spider(keyword: str, shared_list):
#     try:
#         process = CrawlerProcess(get_project_settings())
#         process.crawl(GoogleSearchSpider, keyword=keyword, results_list=shared_list)
#         process.start()
#     except Exception as e:
#         print(f"Error in Scrapy process: {e}")

@api_appChat.post("/chatbot/query")
async def chatbot_query(
        item: Item, 
        x_user_id:Optional[str] = Header(None)
    ):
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

        # access_token = user['access_token']

        chatbot_response_gen = chatbot.updated_llm_ans(
            module=item.module,
            query=query_qn,
            regenerate=False,
            profile=item.profile,
            x_user_id=x_user_id,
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
@api_appChat.post("/chatbot/scrape")
async def scrape_keyword(
        request: KeywordRequest, 
        x_user_id:Optional[str] = Header(None)
    ):
    history = chatbot._get_or_create_history(user_id=None, session_id=request.session_id, x_user_id=x_user_id )
    questions_only = [msg for msg in history.messages if isinstance(msg, HumanMessage)][-3:]

    synth_query = await chatbot.get_synthesized_query(request.keyword, questions_only)
    print('synth_query', synth_query)

    payload = {
        "question": synth_query,
        "session_id": request.session_id,
        "context_suffix": request.context_suffix,
        "max_results": request.max_results,
        "priority_websites": request.priority_websites,
        "enable_fallback": request.enable_fallback,
        "use_question_history": request.use_question_history,
        "num_links": request.num_links
    }
    payload = {k: v for k, v in payload.items() if v is not None}

    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(chatbotSettings.SCRAPE_URL, json=payload) as resp:
                if resp.status != 200:
                    raise HTTPException(status_code=resp.status, detail=await resp.text())
                api_response = await resp.json()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to call scraping API: {e}")

    parsed_results = api_response.get("results", [])
    other_sources_data = api_response.get("other_sources", [])
    user_id = None
    user_id = x_user_id

    if not parsed_results:
        return StreamingResponse(
            chatbot.generate_response(
                query=request.keyword,
                regenerate=False,
                profile=None,
                context=None,
                user_id=user_id,
                session_id=request.session_id,
                source="None"
            ),
            media_type="application/json"
        )

    # Build context from source
    source, context = chatbot.build_prompt_and_source(parsed_results, other_sources_data)

    # ROUTER: Check token count
    MAX_TOKEN_DIRECT_PASS = chatbotSettings.TOKEN_LEN
    CHUNK_SIZE = 384
    CHUNK_OVERLAP = CHUNK_SIZE // 5
    context_token_count = chatbot.count_tokens(context)
    if context_token_count < MAX_TOKEN_DIRECT_PASS:
        #print("inside less than count token")
        return StreamingResponse(
            chatbot.generate_response(
                query=synth_query,
                regenerate=False,
                context=context,
                history=history,
                source=source
            ),
            media_type="application/json"
        )
    
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    if isinstance(context, list):
        context = "\n".join(
            item.get("content", "") if isinstance(item, dict) else str(item)
            for item in context
        )
    else:
        context = str(context)

    chunks = splitter.create_documents([context])
    chunk_texts = [doc.page_content for doc in chunks]
    chunk_embeddings = chatbot.embeddings.embed_documents(chunk_texts)

    # Embed query
    query_embedding = chatbot.embeddings.embed_query(request.keyword)

    # Build FAISS index
    index = chatbot.build_faiss_index(chunk_embeddings)

    # Retrieve top N chunks (e.g., N=10)
    top_indices_stage1 = chatbot.retrieve_top_k(index, query_embedding, k=chatbotSettings.K_SCRAPE)
    retrieved_chunks_stage1 = [chunk_texts[i] for i in top_indices_stage1]

    # Stage 2: Further chunk and re-retrieve if still large
    reduced_context = "\n\n".join(retrieved_chunks_stage1)
    print(reduced_context , len(reduced_context))
    if chatbot.count_tokens(reduced_context) > MAX_TOKEN_DIRECT_PASS:
        print("inside greater than count token")
        stage2_chunks = splitter.create_documents(retrieved_chunks_stage1)
        stage2_texts = [doc.page_content for doc in stage2_chunks]
        stage2_embeddings = chatbot.embeddings.encode(stage2_texts, convert_to_numpy=True, normalize_embeddings=True)

        index2 = chatbot.build_faiss_index(stage2_embeddings)
        top_indices_stage2 = chatbot.retrieve_top_k(index2, query_embedding, k=10)
        retrieved_chunks_stage2 = [stage2_texts[i] for i in top_indices_stage2]

        llama_context = "\n\n".join(retrieved_chunks_stage2)
    else:
        llama_context = reduced_context
    print(f"[DEBUG] Final llama_context tokens: {chatbot.count_tokens(llama_context)}")
  # safeguard hard limit
    
    # session_request_map[request.session_id] = request.request_id

    return StreamingResponse(
        chatbot.generate_response(
            query=synth_query,
            regenerate=False,
            context=llama_context,
            history=history,
            source=source
        ),
        media_type="application/json"
    )

# @api_appChat.post("/chatbot/cancel")
# async def cancel_session_stream(cancel: Cancel):
#     session_id = cancel.session_id 
#     if not session_id:
#         raise HTTPException(status_code=400, detail="Missing session_id")

#     request_id = session_request_map.pop(session_id, None)
#     if not request_id:
#         raise HTTPException(status_code=404, detail=f"No request_id found for session_id {session_id}")

#     # Forward cancellation to vLLM
#     async with aiohttp.ClientSession() as session:
#         async with session.post("http://localhost:8000/cancel", json={"request_id": request_id}) as resp:
#             text = await resp.text()
#             return {"status": resp.status, "detail": text}
 # adjust per your LLaMA context limit

# # @api_appChat.post("/chatbot/scrape")
# async def scrape_keyword(request: KeywordRequest, user=Depends(verify_token)):
#     # Prepare payload for the previous scraping API
#     history = chatbot._get_or_create_history(user_id=None, session_id=request.session_id , access_token=user['access_token'])
#     questions_only = [msg for msg in history.messages if isinstance(msg, HumanMessage)][-3:]

#     synth_query = await chatbot.get_synthesized_query(request.keyword, questions_only)
#     print('synth_query' , synth_query)
#     payload = {
#         "question": synth_query,
#         "session_id": request.session_id,
#         "context_suffix": request.context_suffix,
#         "max_results": request.max_results,
#         "priority_websites": request.priority_websites,
#         "enable_fallback": request.enable_fallback,
#         "use_question_history": request.use_question_history,
#         "num_links": request.num_links
#     }
#     # Remove None values for cleaner payload
#     payload = {k: v for k, v in payload.items() if v is not None}
#     # Make async HTTP POST request to the previous API
#     async with aiohttp.ClientSession() as session:
#         try:
#             async with session.post(chatbotSettings.SCRAPE_URL, json=payload) as resp:
#                 if resp.status != 200:
#                     raise HTTPException(status_code=resp.status, detail=await resp.text())
#                 api_response = await resp.json()
#         except Exception as e:
#             raise HTTPException(status_code=500, detail=f"Failed to call scraping API: {e}")

#     parsed_results = api_response.get("results", [])
#     other_sources_data = api_response.get("other_sources", [])
#     user_id = None

#     if not parsed_results:
#         return StreamingResponse(
#             chatbot.generate_response(
#                 query=request.keyword,
#                 regenerate=False,
#                 profile=None,
#                 context=None,
#                 user_id=user_id,
#                 session_id=request.session_id,
#                 source="None"
#             ),
#             media_type="application/json"
#         )

#     # Get only the source (no prompt)
#     source, context = chatbot.build_prompt_and_source(parsed_results,other_sources_data)
#     return StreamingResponse(
#         chatbot.generate_response(
#             query=synth_query,
#             regenerate=False,
#             context=context,
#             history=history,
#             source=source
#         ),
#         media_type="application/json"
#     )
