import json
import os
import torch
from dataclasses import dataclass
from sentence_transformers import SentenceTransformer, util
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.retrievers.document_compressors import CrossEncoderReranker
from core.embeddings import CustomSentenceTransformerEmbeddings
from sentence_transformers.cross_encoder import CrossEncoder as STransformersCrossEncoder
from core.embeddings_BAAI import CustomBGEEmbeddings
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from typing import List, Dict, Any
from difflib import SequenceMatcher
from langchain_core.runnables import RunnablePassthrough
from operator import itemgetter
from langchain_core.runnables import RunnablePassthrough
from langchain_core.messages import HumanMessage , AIMessage
from core.api_history import ApiChatMessageHistory
import re
import io
import ast
import base64
import matplotlib
import seaborn
import matplotlib.pyplot as plt
from core.retrievers import load_vector_store ,is_query_searchable, filter_by_score
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain.retrievers import ContextualCompressionRetriever
from langchain_community.cross_encoders import HuggingFaceCrossEncoder
# from core.retrievers_map_reduce import load_vector_store
from core.model.model_loader import load_llm
from core.model.vLLM_model_loader import load_llm as vLLM_load_llm
from core.util import CPU, CUDA
from config.config import chatbotSettings

### NEW: Import necessary components for conversational memory
from langchain.memory import ConversationBufferWindowMemory
from langchain.chains import ConversationChain
from langchain.prompts import MessagesPlaceholder
import json
from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.responses import StreamingResponse, FileResponse
import torch
import sys
import logging
from pathlib import Path
from core.chat_conversional import ChatBot
import asyncio


async def run_llm_stream(runnable_chain, query_qn, llm_context_str):
    buffer = ""
    code_block = ""
    full_text_response = ""
    inside_code = False

    # Create the stream with chat history included
    llm_stream = runnable_chain.astream({
        "input": query_qn,
        "context": llm_context_str,
        "chat_history": [],
        "query": query_qn
    })

    print("Streaming response...\n")

    async for chunk in llm_stream:
        #print("Chunk received:", chunk)
        buffer += chunk.content  # Assuming chunk has a `.content` attribute

        if "```" in buffer and not inside_code:
            parts = buffer.split("```", 1)
            text_before = parts[0]
            if text_before:
                full_text_response += text_before
                print(text_before, end="", flush=True)
            inside_code = True
            code_block = parts[1]
            buffer = ""
            continue

        elif "```" in buffer and inside_code:
            parts = buffer.split("```", 1)
            code_block += parts[0]
            result = process_code(code_block)

            if result["type"] == "image":
                print("\n[Image Generated]", result["data"])
            elif result["type"] == "error":
                print("\n[Code Error]", result["data"])
            else:
                print("\n[Code Output]\n", result["result"])

            inside_code = False
            code_block = ""
            buffer = parts[1]
            continue

        elif not inside_code:
            full_text_response += buffer
            print(buffer, end="", flush=True)
            buffer = ""

    # Print any leftover buffer
    if buffer:
        full_text_response += buffer
        print(buffer, end="", flush=True)

    print("\n\nStream complete.")

    return full_text_response


chatbot = ChatBot() 


if __name__ == "__main__":
    query_qn = "MoU with Sri Lanka"
    module = "DOCUMENTS"
    # user_session_id = "685e3fec09841b998b84cae3"
    # access_token = "lDcCPfTvTDetercBRUFwReqZ46h25ig-MPopdP2RPFo"
    # history = chatbot._get_or_create_history(user_id=None, session_id=user_session_id , access_token=access_token)
    # previous_messages = history.messages
    #print(f"Flow Step 2: Loaded {len(previous_messages)} messages for user.")
    context_dict, source=chatbot.retriever_data(module, query_qn, False, "literature")


    if isinstance(context_dict, dict) and context_dict:
        all_content_parts = [chunk['content'] for chunks in context_dict.values() for chunk in chunks]
        llm_context_str = "\n\n---\n\n".join(all_content_parts)
    else:
        llm_context_str = "No relevant context was found in the documents."

    # 2. Load system prompt
    system_template = chatbot.load_prompt("/media/ailab/DATA1/GitRepo/mikrProject/backend/services/chatbot/core/prompts/chatbot_prompt.txt") 


    prompt = ChatPromptTemplate.from_messages([
        ("system", system_template),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
    ])
    runnable_chain = prompt | chatbot.vllm

    llm_stream = runnable_chain.astream({
        "input": query_qn,
        "context": llm_context_str,
        "chat_history": [],
        "query": query_qn
    })

    print('llm_stream' , llm_stream)

    full_ans=asyncio(run_llm_stream(runnable_chain, query_qn, llm_context_str))
