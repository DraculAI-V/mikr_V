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
import re
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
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
from core.util import CPU, CUDA
from config.config import chatbotSettings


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
        # Initialize embeddings model
        embeddings_model = SentenceTransformer(self.model_name, device='cuda', trust_remote_code=True)
        # self.embeddings = CustomSentenceTransformerEmbeddings(embeddings_model)
        self.embeddings = CustomBGEEmbeddings(embeddings_model)
        
        # Setup text splitter and chat history storage
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)
        self.chat_histories_local = {}
        self.chat_histories_rag = {}
        
        base_path = chatbotSettings.PDFS_FOLDER
        self.profiles = self.get_profiles(base_path)
        
        # Load the language model
        self.llm = load_llm(self.model_repo, self.temperature, self.max_len, self.k, self.top_p)
        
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
                    #  model_kwargs={'max_length': 512} # If you need to pass specific kwargs to underlying ST model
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
    
    def process_code(self, code):
        print('code inside process_code', code)

        # Execute the collected code directly
        local_vars = {}
        emoji = "⚠️" # A professional warning emoji
        try:
            exec(code, {"plt": plt}, local_vars)

            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            plt.close()
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            
            return {
                "type": "image",
                "data": img_base64
            }

        except Exception as e:
            return {
                "type": "error",
                "data": f"{emoji} Failed to Generate Image. Please check your input or try again"
            }

    

    def retriever_data(self, module, query, regenerate, profile):
        """
        Retrieve relevant documents for a given query from the vector store.
        
        Args:
            module (str): The module to query.
            query (str): The user's question.
            regenerate (bool): Whether to use regeneration vector store.
            profile (str): The user profile.
                
        Returns:
            tuple: (concatenated document content with inline links, source document metadata)
                - The first element is a dictionary mapping source names to document details with inline links.
                - The second element is a dictionary mapping source names to raw document details.
        """
        try:
            # Debug: Print the query and module.
            print(f"Retrieving data for module: {module}, query: {query}")
            
            # --- Minimal Intent Classifier Check ---
            if not is_query_searchable(query):
                print("Query deemed too generic for retrieval.")
                return {}, {}  # Or you could return a message indicating no retrieval.
            
            # Get the appropriate retriever
            # (If you want to force only normal retrieval, consider ignoring `regenerate`)
            retriever = self.regenerate_vectorstore[profile][module] if regenerate else self.vector_stores[profile][module]

            print("--"*20)

            
            if self._reranker_compressor_instance: # This is the LangChain component
                print("Using BGE Reranker.")
                if hasattr(retriever, 'search_kwargs') and isinstance(retriever.search_kwargs, dict):
                    original_k = retriever.search_kwargs.get('k', 4)
                    # Ensure self._reranker_compressor_instance.top_n exists
                    # top_n WILL exist on a CrossEncoderReranker instance if it's not None
                    new_k = max(original_k, self._reranker_compressor_instance.top_n * 3)
                    retriever.search_kwargs['k'] = new_k
                    print(f"Adjusted base retriever k to: {retriever.search_kwargs['k']} for reranking.")
                elif hasattr(retriever, 'k'): # Simpler retrievers might have 'k' directly
                    original_k = retriever.k
                    # top_n WILL exist on a CrossEncoderReranker instance if it's not None
                    new_k = max(original_k, self._reranker_compressor_instance.top_n * 3)
                    retriever.k = new_k
                    print(f"Adjusted base retriever k to: {retriever.k} for reranking.")
                # Consider adding an else here if neither k adjustment method applies, though unlikely
                else:
                    print("Could not determine how to adjust 'k' for the base retriever. Using its default.")

                compression_retriever = ContextualCompressionRetriever(
                    base_compressor=self._reranker_compressor_instance, # Use the LangChain component
                    base_retriever=retriever # This is the original retriever (e.g., FAISS vector store retriever)
                )
                retriever_to_use = compression_retriever
            else:
                print("Skipping BGE Reranker (not available or failed to load).")
                retriever_to_use = retriever

            docs = retriever_to_use.invoke(query)
            print(f"Retrieved before threshold  {len(docs)} documents")
            # Optional: Filter by similarity score (if applicable)
            # docs = filter_by_score(docs, threshold=0.6)
            
            # Debug: Print number of docs retrieved.
            #print(f"Retrieved {len(docs)} documents")

            
            print("--"*20)
            source_documents = {}       # Raw document data grouped by source.
            source_documents_llm = {}   # Document data formatted with inline Markdown links.
            
            # Iterate over retrieved documents.
            for doc in docs:
                source_element = os.path.basename(doc.metadata.get('source'))
                
                # Ensure page is an integer. (This variable may be used for page, row, or slide number.)
                page = doc.metadata.get('page_number', 0)
                if isinstance(page, str):
                    try:
                        page = int(page)
                    except ValueError:
                        page = 0

                # Populate the raw source documents dictionary.
                if source_element not in source_documents:
                    source_documents[source_element] = []
                source_documents[source_element].append({
                    'content': doc.page_content,
                    'page': page
                })
                
                # Determine the label based on file extension.
                if source_element.lower().endswith('.xlsx'):
                    label = f"Row {page}"
                elif source_element.lower().endswith('.docx'):
                    label = f"Slide {page}"
                else:
                    label = f"Page {page}"

                # Build the inline link formatted using Markdown.
                content_with_link = f"{doc.page_content} ([{source_element} - {label}](#))"

                # Populate the LLM-friendly source documents dictionary.
                if source_element not in source_documents_llm:
                    source_documents_llm[source_element] = []
                source_documents_llm[source_element].append({
                    'content': content_with_link,
                    'page': page,
                    'document_name': source_element
                })
                # source_element = os.path.basename(doc.metadata.get('source'))
                # # print(f"Doc: {doc.metadata.get('source')} | Snippet: {doc.page_content[:200]}")
                
                # # Ensure page is an integer. (This variable may be used for page, row, or slide number.)
                # page = doc.metadata.get('page_number', 0)
                # if isinstance(page, str):
                #     try:
                #         page = int(page)
                #     except ValueError:
                #         page = 0

                # # Populate the raw source documents dictionary.
                # if source_element not in source_documents:
                #     source_documents[source_element] = []
                # source_documents[source_element].append({
                #     'content': doc.page_content,
                #     'page': page
                # })
                
                # # Determine the label based on file extension.
                # if source_element.lower().endswith('.xlsx'):
                #     label = f"Row {page}"
                # elif source_element.lower().endswith('.docx'):
                #     label = f"Slide {page}"
                # else:
                #     label = f"Page {page}"

                # # only add a citation link if we have a positive page/row/slide number
                # if page and page > 0:
                #     url = f"/documents/{source_element}#page={page}"
                #     citation = f" ([{source_element} - {label}]({url}))"
                # else:
                #     citation = ""  # no citation if we don't have a valid page

                # # build your LLM context chunk
                # content_with_link = doc.page_content.strip() + citation

                # source_documents_llm.setdefault(source_element, []).append({
                #     'content': content_with_link,
                #     'page': page,
                #     'document_name': source_element
                # })
                            
            # Debug: Print final count of source documents.
            print(f"Returning {len(source_documents)} source document groups")
            print(source_documents_llm)    
            # Return both versions: LLM-friendly with inline links and raw metadata.
            return source_documents_llm, source_documents
            
        except Exception as e:
            print("Error in retriever_data:", e)
            return (
                "An error occurred while retrieving the data. Please try again later, or contact the Developer Team if the issue persists.",
                ["We apologize for the inconvenience and appreciate your patience."]
            )
    def updated_llm_ans(self, module, query, regenerate, profile, user_id, user_session_id):
        """
        Generate a conversational, context-aware answer using LCEL,
        while streaming results in the specific JSON format required by the UI.
        """
        # --- PREPARATION (From New Function) ---
        # This part remains the same: get history, retrieve context, build the prompt.

        history = self._get_or_create_history(user_id=user_id, session_id=user_session_id)
        previous_messages = history.messages
        print(f"Flow Step 2: Loaded {len(previous_messages)} messages for user '{user_id}'.")

        # 1. Retrieve RAG context and source information
        context_dict, source = self.retriever_data(module, query, regenerate, profile)

        # 2. Format the retrieved context into a single string
        if isinstance(context_dict, dict) and context_dict:
            all_content_parts = [chunk['content'] for chunks in context_dict.values() for chunk in chunks]
            llm_context_str = "\n\n---\n\n".join(all_content_parts)
        else:
            llm_context_str = "No relevant context was found in the documents."

        # 3. Define the prompt template using LCEL components
        system_template = self.load_prompt("/media/ailab/DATA1/GitRepo/mikrProject/backend/services/chatbot/core/prompts/chatbot_prompt1.txt")
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_template),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
        ])

        # 4. Create the core LCEL chain
        runnable_chain = prompt | self.llm
        
        print("Flow Step 3: Generating new answer...")

        # --- STREAMING & DATA COLLECTION (Merged Logic) ---
        # This generator now produces the JSON format from the OLD function.
        def stream_and_collect_generator():
            full_text_response = ""
            processed_code_output = None
            
            # First, yield the source information, just like the old function did.
            # Note: The old function used '{"status": "streaming", "source": source}', 
            # we'll use a dedicated source message for clarity. If you need the exact
            # old format, change this line.
            yield json.dumps({"type": "source", "data": source}) + "\n"

            llm_stream = runnable_chain.stream({
                "input": query, 
                "context": llm_context_str, 
                "chat_history": previous_messages
            })
            
            code_block, inside_code, buffer = "", False, ""
            
            # In LCEL, stream() yields AIMessageChunk objects. We need their .content
            for chunk in llm_stream:
                content = chunk.content
                buffer += content

                # --- Code block detection logic (Improved from both versions) ---
                if "```" in buffer and not inside_code:
                    parts = buffer.split("```", 1)
                    text_before = parts[0]
                    if text_before:
                        full_text_response += text_before
                        # Yield in OLD format: {"status": "streaming", "answer": ...}
                        yield json.dumps({"status": "streaming", "answer": text_before}) + "\n"
                    
                    # Yield in OLD format: {"status": "execution_started"}
                    yield json.dumps({"status": "execution_started", "answer": ""}) + "\n"
                    inside_code = True
                    code_block = parts[1] # Start accumulating the code
                    buffer = ""

                elif "```" in buffer and inside_code:
                    parts = buffer.split("```", 1)
                    code_block += parts[0]
                    
                    # Process the completed code block
                    result = self.process_code(code_block)
                    processed_code_output = result # Save for DB

                    # Yield results in OLD format
                    if result.get("type") == "image":
                        yield json.dumps({"status": "image_generated", "image": result.get("data")}) + "\n"
                    elif result.get("type") == "error":
                        yield json.dumps({"status": "code_error", "error": result.get("data")}) + "\n"
                    else: # Assumes other types are text-based results
                        yield json.dumps({"status": "code_executed", "result": result}) + "\n"
                    
                    inside_code = False
                    code_block = ""
                    buffer = parts[1] # Anything after the closing ```

                elif not inside_code:
                    full_text_response += buffer
                    # Yield in OLD format: {"status": "streaming", "answer": ...}
                    yield json.dumps({"status": "streaming", "answer": buffer}) + "\n"
                    buffer = ""
            
            # Handle any remaining text in the buffer after the loop
            if buffer and not inside_code:
                full_text_response += buffer
                yield json.dumps({"status": "streaming", "answer": buffer}) + "\n"

            # Yield completion signals in OLD format
            yield json.dumps({"status": "complete"}) + "\n"
            yield json.dumps({"status": "stream complete"}) + "\n"
            
            # Return the fully collected data for saving to the database
            return full_text_response, processed_code_output

        # --- EXECUTION AND DATABASE SAVING (From New Function) ---
        # This part remains the same. It consumes the generator and saves the history.
        collected_data = {}
        def run_and_save_results(gen):
            # This magic part `yield from gen` passes all yields from the generator
            # to the caller, and captures the final `return` value.
            final_result = yield from gen
            if final_result:
                 collected_data['text'], collected_data['code'] = final_result
        
        final_generator = run_and_save_results(stream_and_collect_generator())
        yield from final_generator

        # --- Flow Step 4: Send New Answer to Database ---
        print("Flow Step 4: Sending new answer turn to database...")
        final_text = collected_data.get('text', '')
        final_code_output = collected_data.get('code')

        # Create the final list of messages to be saved
        new_messages = [
            HumanMessage(content=query),
            AIMessage(
                content=final_text,
                additional_kwargs={
                    "source": source,
                    "image": final_code_output.get('data') if final_code_output and final_code_output.get('type') == 'image' else None
                }
            )
        ]
        
        # Use add_messages to append the new turn to the history
        history.add_messages(new_messages)
        print(f"Flow complete. History for user '{user_id}' is now updated.")

    def generate_response(self, system_prompt, source):
        if system_prompt is None or source is None:
            print(system_prompt , source)
            # yield error message as JSON string and stop
            yield json.dumps({
                "status": "streaming",
                "answer": "⚠️ Sorry for the delay, we couldn't fetch data right now. Please try again later."
            })
            return  # stop generator here

        response_generator = self.llm.stream(system_prompt)

        yield json.dumps({"status": "streaming", "source": source})
        print("streaming Start")
        code_block = ""
        inside_code = False
        code_delimiter = None  # Can be ``` or ``

        backtick_buffer = ""

        for partial_response in response_generator:
            print("partial_response", partial_response)
            clean_response = partial_response.strip()

            if clean_response in ["<think>", "</think>", "html" ,"python"]:
                continue

            # Collect potential backtick sequences
            if re.match(r"^`+$", clean_response):
                backtick_buffer += clean_response

                # If we've collected a valid delimiter (`` or ```), handle it
                if backtick_buffer in ["``", "```"]:
                    if not inside_code:
                        yield json.dumps({"status": "execution_started" , "answer":""})
                        yield json.dumps({"status": "execution_started" , "answer":""})
                        inside_code = True
                        code_block = ""
                        code_delimiter = backtick_buffer
                        backtick_buffer = ""
                        continue
                    elif backtick_buffer == code_delimiter:
                        inside_code = False
                        result = self.process_code(code_block)
                        print('result' , result)
                        if result["type"] == "image":
                            yield json.dumps({"status": "image_generated", "image": result["data"]})
                        elif result["type"] == "error":
                            yield json.dumps({"status": "code_error", "error": result["data"]})
                        else:
                            yield json.dumps({"status": "code_executed", "result": result})
                        code_delimiter = None
                        backtick_buffer = ""
                        continue
                continue  # Wait to accumulate full backtick
            else:
                # Reset backtick buffer if not part of backtick sequence
                backtick_buffer = ""

            # Accumulate or stream
            if inside_code:
                code_block += partial_response
            else:
                yield json.dumps({"status": "streaming", "answer": partial_response})

        yield json.dumps({"status": "complete"})
        yield json.dumps({"status": "stream complete"})


        # print(full_response)
        #yield json.dumps({"status": "stream complete"})
    
    def scrape_llm_response(self,prompt, source):
        return self.generate_response(prompt, source)
    

    def build_prompt_and_source(self, scraped_data, user_query):
        error_items = [item for item in scraped_data if "error" in item]
        if error_items:
            print('error_items',error_items)
            # Instead of yielding, return None to indicate error
            return None, None

        source_urls = [item.get("url", "") for item in scraped_data]

        system_message_prompt = self.load_prompt("/media/ailab/DATA1/GitRepo/mikrProject/backend/services/chatbot/core/prompts/old_prompt.txt")

        chat_prompt = ChatPromptTemplate.from_messages([system_message_prompt])

        context = "\n\n".join(
            f"[{item['title']}]({item['url']}) - {item['content'].strip()}" for item in scraped_data
        )
        print("DEBUG scraped_data:", scraped_data)
        
        
        formatted_prompt = chat_prompt.format_prompt(query=user_query, context=context)
        source = ", ".join(source_urls)
        print("DEBUG formatted_prompt:", formatted_prompt)
        print("DEBUG source:", source)
        return formatted_prompt, source


        

       
       