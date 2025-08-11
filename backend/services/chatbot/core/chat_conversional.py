import json
import os
import aiohttp
import faiss
from fastapi import requests
import torch
from dataclasses import dataclass
from sentence_transformers import SentenceTransformer, util
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.retrievers.document_compressors import CrossEncoderReranker
import numpy as np
from core.embeddings import CustomSentenceTransformerEmbeddings
from sentence_transformers.cross_encoder import CrossEncoder as STransformersCrossEncoder
from core.embeddings_BAAI import CustomBGEEmbeddings
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory
from typing import List, Dict, Any, Tuple
from difflib import SequenceMatcher
from langchain_core.runnables import RunnablePassthrough , Runnable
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
matplotlib.use('Agg')  # Use non-GUI backend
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
from transformers import AutoTokenizer
### NEW: Import necessary components for conversational memory
from langchain.memory import ConversationBufferWindowMemory
from langchain.chains import ConversationChain
from langchain.prompts import MessagesPlaceholder


@dataclass
class ChatBot:
    """
    Chat Bot class which handles queries using LLM and vector stores.
    """
    def __init__(self) -> None:
        self.device = CUDA if torch.cuda.is_available() else CPU
        self.model_repo = chatbotSettings.MODEL_REPO
        self.temperature = chatbotSettings.TEMPERATURE
        self.top_p = chatbotSettings.TOP_P
        self.repetition_penalty = chatbotSettings.RP_PENALTY
        self.k = chatbotSettings.K
        self.max_len = chatbotSettings.MAX_LEN
        self.workers = chatbotSettings.WORKERS
        self.chain_type = chatbotSettings.CHAIN_TYPE
        self.model_name = chatbotSettings.MODEL_NAME
        self.re_ranker = chatbotSettings.BGE_RERANKER_MODEL_PATH
        self.top_n = 10

        self.tokenizer = AutoTokenizer.from_pretrained("nreimers/MiniLM-L6-H384-uncased")
        # MongoDB Configuration from your settings file
        # Initialize embeddings model
        embeddings_model = SentenceTransformer(self.model_name, device='cuda', trust_remote_code=True)
        # self.embeddings = CustomSentenceTransformerEmbeddings(embeddings_model)
        self.embeddings = CustomBGEEmbeddings(embeddings_model)
        
        # Setup text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)

        ### NEW: Initialize conversation memory management
        # This dictionary will store separate memory buffers for each conversation session.
        # A session is identified by a unique key, e.g., f"{profile}_{module}"
        self.conversation_memories = {}
        # We use a window memory to keep the last 5 interactions, preventing the prompt from getting too long.
        self.conversation_window_k = 5

        self.session_histories = {}
        
        base_path = chatbotSettings.PDFS_FOLDER
        self.history_api_url = chatbotSettings.HISTORY_API_URL
        self.profiles = self.get_profiles(base_path)
        self.url= chatbotSettings.VLLM_BASE_URL
        # Load the language model
        #self.llm = load_llm(self.model_repo, self.temperature, self.max_len, self.k, self.top_p)

        self.vllm = vLLM_load_llm(self.model_repo,self.url, self.temperature, self.max_len, self.k, self.top_p)
        self.synth_query_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an intelligent assistant helping users rewrite their question clearly and independently.

Your job is to:
- Rewrite the latest user query into a **self-contained, standalone version**.
- Use the chat history **only if the current query is vague, unclear, or clearly a follow-up** (e.g., uses "it", "they", "what about", "and", etc.).
- If the current query is already clear and independent, **ignore the chat history** completely and return it with minimal rewriting.
- NEVER answer the question.
- Do NOT guess or expand acronyms unless they were explicitly expanded in previous messages.
- Output only the rewritten question. No explanations, formatting, or answers.
"""),
    # --- Few-shot 1: Acronym not defined, do not expand ---
    ("human", "Previous conversation:\n<no prior messages>\n\nLatest user query: What is NMSAC?"),
    ("ai", "What is NMSAC?"),

    # --- Few-shot 2: Acronym defined in chat history ---
    ("human", "Previous conversation:\n1. I'm reading about the National Medical Safety Advisory Council or NMSAC.\n2. What does it do?\n\nLatest user query: When was NMSAC formed?"),
    ("ai", "When was the National Medical Safety Advisory Council or NMSAC formed?"),
    # --- Few-shot 3: Follow-up case ---
    ("human", "Previous conversation:\n1. What is India's agreement with Iran?\n2. Is it still active?\n\nLatest user query: Any stakeholders?"),
    ("ai", "Who are the stakeholders in India's agreement with Iran?"),

    # --- Few-shot 4: Independent query, ignore context ---
    ("human", "Previous conversation:\n1. What is India's agreement with Iran?\n2. Is it still active?\n\nLatest user query: What is PANI?"),
    ("ai", "What is PANI?"),

    # --- Few-shot 5: Vague follow-up made explicit ---
    ("human", "Previous conversation:\n1. Tell me about Maitri program.\n2. Does it involve private sector?\n\nLatest user query: And in Virtual Trade Corridor?"),
    ("ai", "Does the Virtual Trade Corridor involve the private sector?"),

    # Your actual chat history starts here:
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "Latest user query: {query}")
])

        self.synth_query_chain: Runnable = self.synth_query_prompt | self.vllm 
        # Initialize vector stores for each profile and module
        self.vector_stores = {}
        self.regenerate_vectorstore = {}
        
        for profile in self.profiles:
            self.vector_stores[profile] = {}
            self.regenerate_vectorstore[profile] = {}
            for module in self.profiles[profile]:
                print("loading vector of profile:", profile, "module:", module)
                self.vector_stores[profile][module] = load_vector_store(
                    module, self.embeddings, self.k)
                
        self._langchain_cross_encoder = None     # Stores the LangChain BaseCrossEncoder compatible instance
        self._reranker_compressor_instance = None # Stores the CrossEncoderReranker LangChain component

        # Load the CrossEncoder model (the heavy part) and wrap it
        if self.re_ranker: # Only attempt if path is provided
            try:
                print(f"Attempting to initialize LangChain HuggingFaceCrossEncoder with path: {self.re_ranker}")
                # Use LangChain's HuggingFaceCrossEncoder wrapper directly.
                # This wrapper handles loading the sentence-transformers model internally.
                self._langchain_cross_encoder = HuggingFaceCrossEncoder(
                    model_name=self.re_ranker, # Pass the path/name here
                )
                print("LangChain HuggingFaceCrossEncoder loaded successfully.")

            except Exception as e:
                print(f"CRITICAL: Error loading/wrapping BGE Reranker with HuggingFaceCrossEncoder from {self.re_ranker}: {e}")
                import traceback
                traceback.print_exc()
                print("Reranking will be disabled.")
                self._langchain_cross_encoder = None # Explicitly set to None on failure
        else:
            print("Reranker path (self.re_ranker) not configured. Reranking will be skipped.")

        # If LangChain's CrossEncoder model wrapper loaded, create the LangChain Reranker component
        if self._langchain_cross_encoder:
            try:
                print("Creating LangChain CrossEncoderReranker component.")
                self._reranker_compressor_instance = CrossEncoderReranker(
                    model=self._langchain_cross_encoder, # Pass the LangChain wrapper instance
                    top_n=self.top_n
                )
                print(f"LangChain CrossEncoderReranker component created successfully with top_n : {self.top_n}.")
            except Exception as e:
                print(f"CRITICAL: Error creating CrossEncoderReranker component: {e}")
                import traceback
                traceback.print_exc()
                print("Reranking will be disabled.")
                self._reranker_compressor_instance = None # Ensure it's None if this step fails
        else:
            self._reranker_compressor_instance = None


    ### NEW: Helper method to manage conversation memory
    def _get_or_create_history(self, user_id: str, session_id: str , access_token:str ) -> BaseChatMessageHistory:
        """Initializes our custom history class with separate identifying fields."""
        return ApiChatMessageHistory(
            api_base_url=self.history_api_url,
            user_id=user_id,
            access_token = access_token,
            session_id=session_id,
        )

    def count_tokens(self, text_or_list) -> int:
        if isinstance(text_or_list, list):
            joined = "\n".join(
                item.get("content", "") if isinstance(item, dict) else str(item)
                for item in text_or_list
            )
        else:
            joined = text_or_list
        return len(self.tokenizer.encode(joined, add_special_tokens=False))


    def trim_to_token_limit(self, text: str, max_tokens: int) -> str:
        tokens = self.tokenizer.encode(text, add_special_tokens=False)
        return self.tokenizer.decode(tokens[:max_tokens])

    def get_profiles(self, base_path):
        profiles = {}
        for dir1 in os.listdir(base_path):
            dir1_path = os.path.join(base_path, dir1)
            if os.path.isdir(dir1_path):
                second_level_dirs = [dir2 for dir2 in os.listdir(dir1_path) if os.path.isdir(os.path.join(dir1_path, dir2))]
                second_level_dirs.append('DOCUMENTS')
                profiles[dir1] = second_level_dirs
        return profiles

    def load_prompt(self ,file_path):
        with open(file_path, 'r') as f:
            return f.read().strip()
        
    def detect_code(self, response):
        if '```' in response:
            return True
        if re.search(r'\b(def|class|import|for|if|else|plt\.|plot|matplotlib)\b', response):
            return True
        return False
    
    async def get_synthesized_query(self, latest_query: str, chat_turns: list) -> str:
       try:
          result = await self.synth_query_chain.ainvoke({
            "chat_history": chat_turns,
            "query": latest_query
           })
          synthesized = result.content.strip()

        # Heuristic: If answer looks too long or contains formatting/emoji, treat it as invalid
          if len(synthesized.split()) > 30 or any(tok in synthesized for tok in ["\n", "**", ":", "1.", "2.", "📈", "👉"]):
             print("Length query answer",synthesized)
             print("⚠️ Detected answer instead of synthesized query. Reverting to original query.")
             return latest_query.strip()

          return synthesized

       except Exception as e:
          print("⚠️ Synth Query Gen Failed:", e)
          return latest_query.strip()

    
    def process_code(self, code):
        print('code inside process_code', code)
        local_vars = {}
        emoji = "⚠️"
        try:
            exec(code, {"plt": plt}, local_vars)
            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            plt.close()
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            return {"type": "image", "data": img_base64}
        except Exception as e:
            return {"type": "error", "data": f"{emoji} Failed to Generate Image. Please check your input or try again"}

    # def count_tokens(self,text):
    #     return len(self.embeddings.embed_documents(text))

    def build_faiss_index(self , embeddings_np):
        embeddings = np.array(embeddings_np).astype('float32')  # convert list to numpy array
        index = faiss.IndexFlatIP(embeddings.shape[1])
        index.add(embeddings)
        return index

    def retrieve_top_k(self, index, query_embedding_np, k):
        query_embedding_np = np.array(query_embedding_np, dtype='float32')
        if query_embedding_np.ndim == 1:
            query_embedding_np = query_embedding_np.reshape(1, -1)
        D, I = index.search(query_embedding_np, k)
        return I[0]


    def retriever_data(self, module, query, regenerate, profile , chat_context: str = ""):
        """
        Retrieve relevant documents for a given query from the vector store.
        
        Args:
            module (str): The module to query.
            query (str): The user's question.
            regenerate (bool): Whether to use regeneration vector store.
            profile (str): The user profile.
            chat_context (str): Optional string of previous HumanMessage contents to broaden the query.
        
                
        Returns:
            tuple: (concatenated document content with inline links, source document metadata)
                - The first element is a dictionary mapping source names to document details with inline links.
                - The second element is a dictionary mapping source names to raw document details.
        """
        try:
            if chat_context:
                full_query = f"{chat_context.strip()}\n{query.strip()}"
            else:
                full_query = query.strip()

            print(f"Retrieving data for module: {module}")
            print(f"Final full_query used for retrieval:\n{full_query}")

            
            if not is_query_searchable(query):
                print("Query deemed too generic for retrieval.")
                return {}, {}
            
            retriever = self.regenerate_vectorstore[profile][module] if regenerate else self.vector_stores[profile][module]
            print("--"*20)

            if self._reranker_compressor_instance:
                print("Using BGE Reranker.")
                if hasattr(retriever, 'search_kwargs') and isinstance(retriever.search_kwargs, dict):
                    original_k = retriever.search_kwargs.get('k', 4)
                    new_k = max(original_k, self._reranker_compressor_instance.top_n * 3)
                    retriever.search_kwargs['k'] = new_k
                    print(f"Adjusted base retriever k to: {retriever.search_kwargs['k']} for reranking.")
                elif hasattr(retriever, 'k'):
                    original_k = retriever.k
                    new_k = max(original_k, self._reranker_compressor_instance.top_n * 3)
                    retriever.k = new_k
                    print(f"Adjusted base retriever k to: {retriever.k} for reranking.")
                else:
                    print("Could not determine how to adjust 'k' for the base retriever. Using its default.")

                compression_retriever = ContextualCompressionRetriever(
                    base_compressor=self._reranker_compressor_instance,
                    base_retriever=retriever
                )
                retriever_to_use = compression_retriever
            else:
                print("Skipping BGE Reranker (not available or failed to load).")
                retriever_to_use = retriever

            docs = retriever_to_use.invoke(full_query)
            print(f"Retrieved before threshold  {len(docs)} documents")
            
            print("--"*20)
            source_documents = {}
            source_documents_llm = {}
            
            for doc in docs:
                source_element = os.path.basename(doc.metadata.get('source'))
                page = doc.metadata.get('page_number', 0)
                if isinstance(page, str):
                    try: page = int(page)
                    except ValueError: page = 0

                if source_element not in source_documents:
                    source_documents[source_element] = []
                source_documents[source_element].append({'content': doc.page_content, 'page': page})
                
                label = f"Row {page}" if source_element.lower().endswith('.xlsx') else (f"Slide {page}" if source_element.lower().endswith('.docx') else f"Page {page}")
                content_with_link = f"{doc.page_content} ([{source_element} - {label}](#))"

                if source_element not in source_documents_llm:
                    source_documents_llm[source_element] = []
                source_documents_llm[source_element].append({'content': content_with_link, 'page': page, 'document_name': source_element})
                            
            print(f"Returning {len(source_documents)} source document groups")
            return source_documents_llm, source_documents
            
        except Exception as e:
            print("Error in retriever_data:", e)
            return ("An error occurred while retrieving the data.", [])
    async def retrieve_documents_from_api(self,query: str, api_url: str = "http://192.168.1.43:8000/search") -> Tuple[str, List[str]]:
        """
        Retrieve documents from the API endpoint using async aiohttp
        
        Args:
            query: The search query/question
            api_url: The API endpoint URL
            
        Returns:
            Tuple of (context_string, source_list)
        """
        try:
            # Prepare the request payload - only question parameter
            payload = {
                "question": query
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post("http://192.168.1.43:8000/search_flat", json=payload) as resp:
                    if resp.status != 200:
                        error_text = await resp.text()
                        print(f"API request failed with status {resp.status}: {error_text}")
                        return "Error retrieving documents from API.", []
                    
                    api_response = await resp.json()
            
            # Extract results from API response (assuming it returns a list directly)
            data = api_response if isinstance(api_response, list) else api_response.get("results", [])
            
            # Extract context and sources
            if isinstance(data, list) and data:
        # Combine all chunk_text into context with document names
                all_chunks = []
                sources = set()

                for item in data:
                    if isinstance(item, dict) and 'chunk_text' in item:
                        doc_name = item.get('document_name', 'Unknown Document')
                        chunk_text = item['chunk_text']
                        
                        # Format each chunk with its document name
                        formatted_chunk = f"Document: {doc_name}\n\n{chunk_text}"
                        all_chunks.append(formatted_chunk)
                        
                        sources.add(doc_name)

                # Join all chunks with separator
                llm_context_str = "\n\n---\n\n".join(all_chunks)

                return llm_context_str, list(sources)
            else:
                return "No relevant context was found in the documents.", []
                
        except aiohttp.ClientError as e:
            print(f"API request failed: {e}")
            return "Error retrieving documents from API.", []
        except Exception as e:
            print(f"Unexpected error: {e}")
            return "Unexpected error occurred while retrieving documents.", []

    # Replace your existing code with this:
    async def get_context_from_api(self,synth_query: str,question_context_str: str = None) -> Tuple[str, List[str]]:
        """
        Get context from API instead of retriever_data
        
        Args:
            synth_query: The query to search for
            module: Module parameter (not used in API call but kept for compatibility)
            regenerate: Regenerate parameter (not used in API call but kept for compatibility)
            profile: Profile parameter (not used in API call but kept for compatibility)
            question_context_str: Previous chat context to concatenate with query
            
        Returns:
            Tuple of (context_string, source_list)
        """
        # Concatenate previous context with current query
        if question_context_str:
            full_query = f"{question_context_str.strip()}\n{synth_query.strip()}"
        else:
            full_query = synth_query.strip()
        
        return await self.retrieve_documents_from_api(full_query)
    
    ### MODIFIED: This is the main function to update for conversation.
    async def updated_llm_ans(self, module, query, regenerate, profile,  user_session_id , access_token ):
        try:
            history = self._get_or_create_history(user_id=None, session_id=user_session_id, access_token=access_token)
            previous_messages = history.messages
            questions = history.get_human_messages_only()
            questions_only = [msg for msg in history.messages if isinstance(msg, HumanMessage)][-3:]
            question_context_str = "\n".join([q.content for q in questions[-4:][::-1]])
            chat_history = history.get_recent_chat_turns(max_turns=3)

            print('questions', questions)
            print('Human_questions_passed', list(questions_only))
            print('chat_history', chat_history)
            print(f"Flow Step 2: Loaded {len(chat_history)} messages for user.")

            synth_query = await self.get_synthesized_query(query, questions_only)
            print("🔍 Synthesized Query:", synth_query)

            # 1. Retrieve RAG context
            context_dict, sources = self.retriever_data(module, synth_query, regenerate, profile, chat_context="")
            # llm_context_str, sources = await self.get_context_from_api(
            #         synth_query, 
            #         question_context_str
            #     )
            # print(sources)
            if isinstance(context_dict, dict) and context_dict:
                all_content_parts = [chunk['content'] for chunks in context_dict.values() for chunk in chunks]
                llm_context_str = "\n\n---\n\n".join(all_content_parts)
            else:
                llm_context_str = "No relevant context was found in the documents."

            # 2. Load system prompt
            system_template = self.load_prompt("/media/ailab/DATA1/GitRepo/mikrProject/backend/services/chatbot/core/prompts/chatbot_prompt.txt")

            if not system_template or not sources:
                yield json.dumps({
                    "status": "streaming",
                    "answer": "⚠️ Sorry for the delay, we couldn't fetch data right now. Please try again later."
                })
                yield json.dumps({"status": "stream_complete"})
                return

            prompt = ChatPromptTemplate.from_messages([
                ("system", system_template),
                MessagesPlaceholder(variable_name="chat_history"),
                ("human", "{input}"),
            ])

            runnable_chain = prompt | self.vllm
            print("Flow Step 3: Generating new answer...")



            yield json.dumps({"status": "streaming", "source": list(set(sources))})

            full_text_response = ""
            processed_code_output = None
            code_block = ""
            inside_code = False
            buffer = ""

            print('context', llm_context_str)

            # Start LLM streaming
            llm_stream = runnable_chain.astream({
                "input": query,
                "context": llm_context_str,
                "chat_history": chat_history,
                "query": query
            })

            async for chunk in llm_stream:
                buffer += chunk.content
                print('llm_stream', buffer)

                if "```" in buffer and not inside_code:
                    parts = buffer.split("```", 1)
                    text_before = parts[0]
                    if text_before:
                        full_text_response += text_before
                        yield json.dumps({"status": "streaming", "answer": text_before})
                    inside_code = True
                    code_block = parts[1]
                    buffer = ""
                    continue

                elif "```" in buffer and inside_code:
                    parts = buffer.split("```", 1)
                    code_block += parts[0]
                    yield json.dumps({"status": "execution_started", "answer": ""})
                    result = self.process_code(code_block)
                    processed_code_output = result

                    if result["type"] == "image":
                        yield json.dumps({"status": "image_generated", "image": result["data"]})
                    elif result["type"] == "error":
                        yield json.dumps({"status": "code_error", "error": result["data"]})
                    else:
                        yield json.dumps({"status": "code_executed", "result": result})

                    inside_code = False
                    code_block = ""
                    buffer = parts[1]
                    continue

                elif not inside_code:
                    full_text_response += buffer
                    yield json.dumps({"status": "streaming", "answer": buffer})
                    buffer = ""

            # Remaining buffer
            if buffer:
                full_text_response += buffer
                yield json.dumps({"status": "streaming", "answer": buffer})

            yield json.dumps({"status": "stream_complete"})

            # Save to history
            history.add_messages([
                HumanMessage(content=query),
                AIMessage(
                    content=full_text_response,
                    additional_kwargs={
                        "source": sources,
                        "image": processed_code_output['data'] if processed_code_output and processed_code_output.get("type") == "image" else None
                    }
                )
            ])
            print(f"Flow complete. History for user, session {user_session_id} is now updated.")

        except Exception as e:
            import traceback
            error_message = traceback.format_exc()
            print("🔥 Exception occurred during chat flow:", error_message)
            yield json.dumps({
                "status": "streaming",
                "answer": f"⚠️ An unexpected error occurred while generating a response:\n```{str(e)}```"
            })
            yield json.dumps({"status": "stream_complete"})



    def flatten_history(entries: List[Dict[str, Any]], 
                    max_turns: int = 5,
                    current_question: str = None,
                    similarity_threshold: float = 0.3) -> str:
        history_lines = []

        def is_relevant(prev_q):
            if not current_question or not prev_q:
                return True
            ratio = SequenceMatcher(None, prev_q.lower(), current_question.lower()).ratio()
            return ratio >= similarity_threshold

        filtered_entries = [e for e in entries if is_relevant(e.get("question"))]
        filtered_entries = filtered_entries[-max_turns:]

        for entry in filtered_entries:
            if entry.get("question"):
                history_lines.append(f"User: {entry['question'].strip()}")
            if entry.get("answer"):
                history_lines.append(f"AI: {entry['answer'].strip()}")

        return "\n".join(history_lines)


    async def generate_response(self, query, regenerate, history, context , source):
         # history = self._get_or_create_history(user_id=user_id, session_id=session_id , access_token=access_token)
        #chat_history = history.get_recent_chat_turns(max_turns=3)[::-1]
        # Create full system prompt with chat history

        # Create full system prompt with chat history
        system_template = self.load_prompt("/media/ailab/DATA1/GitRepo/mikrProject/backend/services/chatbot/core/prompts/gcp_prompt.txt")
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_template),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}")
        ])
        # runnable_chain = prompt | self.llm
        runnable_chain = prompt | self.vllm

        yield json.dumps({"status": "streaming", "source": source})

        # Stream response
        llm_stream = runnable_chain.stream({
            "input": query,
            "context": context,
            "chat_history": [],
            "query": query
        })

        full_text_response = ""
        code_block, inside_code, buffer = "", False, ""
        for chunk in llm_stream:
            buffer += chunk.content
            if "```" in buffer and not inside_code:
                parts = buffer.split("```", 1)
                text_before = parts[0]
                if text_before:
                    full_text_response += text_before
                    yield json.dumps({"status": "streaming", "answer": text_before})
                inside_code = True
                code_block = parts[1]
                buffer = ""
            elif "```" in buffer and inside_code:
                parts = buffer.split("```", 1)
                code_block += parts[0]
                result = self.process_code(code_block)
                yield json.dumps(result) 
                inside_code = False
                code_block = ""
                buffer = parts[1]
            elif not inside_code:
                full_text_response += buffer
                yield json.dumps({"status": "streaming", "answer": buffer})
                buffer = ""

        if buffer:
            full_text_response += buffer
            yield json.dumps({"status": "streaming", "answer": buffer})

        yield json.dumps({"status": "stream_complete"})

        history.add_messages([
            HumanMessage(content=query),
            AIMessage(
                content=full_text_response,
                additional_kwargs={"source": source}
            )
        ])

        #print(f"Scraping Flow complete. History for user '{user_id} , session {session_id}' is now updated.")


    # def scrape_llm_response(self, scraped_data, query, user_id, session_id):
    #     source = self.build_prompt_and_source(scraped_data)
    #     return self.generate_response(query=query, regenerate=False, profile=None, user_id=user_id, session_id=session_id, source=source)


    

    def build_prompt_and_source(self, scraped_data,other_sources_data):
        # scraped_data = api_response.get("results", [])
        # other_sources_data = api_response.get("other_sources", [])

        # Filter out items with errors or empty content
        valid_items = [item for item in scraped_data if not item.get("error") and item.get("content")]
        if not valid_items:
            print('No valid content in scraped_data:', scraped_data)
            return None, []

        titles = []
        urls = []
        descriptions = []
        logos = []
        context = []

        for item in valid_items:
            url = (item.get("url") or "").strip()
            title = (item.get("title") or "").strip()
            desc = (item.get("description") or "").strip()
            content = (item.get("content") or "").strip()
            logo = (item.get("logo") or "").strip()

            if url:
                urls.append(url)
                titles.append(title)
                if desc:
                    descriptions.append(desc)
                if logo:
                    logos.append(logo)

            context.append({
                "url": url,
                "title": title,
                "content": content
            })

        # Process other_sources cleanly
        other_titles_urls = []
        for src in other_sources_data:
            o_title = (src.get("title") or "").strip()
            o_url = (src.get("url") or "").strip()
            if o_title and o_url:
                other_titles_urls.append(f"#### {o_title}\n{o_url}")

        source = {
            "titles": "#### " + "\n#### ".join(titles) if titles else "",
            "urls": "#### " + "\n#### ".join(urls) if urls else "",
            "description": "#### " + "\n#### ".join(descriptions) if descriptions else "",
            "logo":  "#### " + "\n#### ".join(logos) if logos else "",
            "other_sources": "\n\n".join(other_titles_urls) if other_titles_urls else ""
        }

        return source, context

