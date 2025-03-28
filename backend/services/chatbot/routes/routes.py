from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse
import torch
import logging
from core.chatbot import ChatBot  # Import chatbot logic
from core.schema.schemas import Item  # Import the schema

api_appChat = APIRouter()
chatbot = ChatBot()  # Initialize chatbot

def remove_prefix_if_present(module: str) -> str:
    return module.lstrip("/")

@api_appChat.post("/chatbot/query")
async def chatbot_query(item: Item):
    """Rest Service endpoint for querying the LLM with a module-specific question."""
    torch.cuda.empty_cache()
    try:
        query_qn = item.question.strip()
        if not query_qn.endswith('?'):
            query_qn += '?'
        regenerate = False

        async def generate_answer(query_qn):
            print(item.profile, item.module)
            response_generator = chatbot.updated_llm_ans(item.module, query_qn, regenerate, item.profile)
            for partial_response in response_generator:
                if partial_response:
                    yield partial_response

    except Exception as ex:
        logging.error(str(ex), exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to query from AI")

    torch.cuda.empty_cache()
    return StreamingResponse(generate_answer(query_qn), media_type="application/json")