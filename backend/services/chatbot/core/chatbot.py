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
    ChatBot class that manages LLM-based question answering using vector stores.
    
    This class is responsible for loading embeddings, initializing vector stores for 
    different profiles and modules, and generating answers by retrieving relevant 
    content from documents and processing it through a language model.
    """
    def __init__(self) -> None:
        """
        Initialize the ChatBot with necessary components and configuration.
        
        Sets up the device (CPU/CUDA), loads embeddings model, initializes text splitter,
        and prepares vector stores for all available profiles and modules.
        """
        # Setup device and configuration parameters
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
        # Initialize embeddings model
        embeddings_model = SentenceTransformer(self.model_name, device='cuda', trust_remote_code=True)
        # self.embeddings = CustomSentenceTransformerEmbeddings(embeddings_model)
        self.embeddings = CustomBGEEmbeddings(embeddings_model)
        
        # Setup text splitter and chat history storage
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)
        self.chat_histories_local = {}
        self.chat_histories_rag = {}
        
        # Get available profiles from the documents folder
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
                     model_kwargs={'max_length': 512} # If you need to pass specific kwargs to underlying ST model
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
                    top_n=10
                )
                print("LangChain CrossEncoderReranker component created successfully.")
            except Exception as e:
                print(f"CRITICAL: Error creating CrossEncoderReranker component: {e}")
                import traceback
                traceback.print_exc()
                print("Reranking will be disabled.")
                self._reranker_compressor_instance = None # Ensure it's None if this step fails
        else:
            self._reranker_compressor_instance = None
                
    
    def get_profiles(self, base_path):
        """
        Discover available profiles and their modules from the directory structure.
        
        Args:
            base_path (str): Path to the directory containing profile folders
            
        Returns:
            dict: A dictionary mapping profile names to their available modules
        """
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
                # else:
                # print("Could not determine how to adjust 'k' for the base retriever. Using its default.")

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
                # print(f"Doc: {doc.metadata.get('source')} | Snippet: {doc.page_content[:200]}")
                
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

                # only add a citation link if we have a positive page/row/slide number
                if page and page > 0:
                    url = f"/documents/{source_element}#page={page}"
                    citation = f" ([{source_element} - {label}]({url}))"
                else:
                    citation = ""  # no citation if we don't have a valid page

                # build your LLM context chunk
                content_with_link = doc.page_content.strip() + citation

                source_documents_llm.setdefault(source_element, []).append({
                    'content': content_with_link,
                    'page': page,
                    'document_name': source_element
                })
                            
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
    def updated_llm_ans(self, module, query, regenerate, profile):
        """
        Generate an answer to a user query by retrieving context and processing through LLM.
        
        This method retrieves relevant documents, constructs a prompt with system
        instructions and the context, then streams the generated response from the LLM.
        
        Args:
            module (str): The module to query against
            query (str): The user's question
            regenerate (bool): Whether to regenerate the answer
            profile (str): The user profile
            
        Yields:
            str: JSON-formatted strings representing partial responses or status updates
        """
        # Retrieve relevant context and source information
        context_dict_from_retriever, source = self.retriever_data(module, query, regenerate, profile)


# --- NEW: Format the context for the LLM ---
        llm_context_str = ""
        if isinstance(context_dict_from_retriever, dict): # Check if it's the expected dict
            all_content_parts = []
            for doc_name, chunks in context_dict_from_retriever.items():
                for chunk_info in chunks:
                    all_content_parts.append(chunk_info['content']) # 'content' already has citation
            llm_context_str = "\n\n---\n\n".join(all_content_parts) # Join with a clear separator
        elif isinstance(context_dict_from_retriever, str): # Handle error message case
            llm_context_str = context_dict_from_retriever
        else:
            llm_context_str = "No context was retrieved or an error occurred." # Fallback
        
        # Construct the system prompt with detailed instructions and retrieved context
        system_template = self.load_prompt("/media/ailab/DATA1/GitRepo/mikrProject/backend/services/chatbot/core/prompts/old_prompt.txt")

        system_message_prompt = SystemMessagePromptTemplate.from_template(
            system_template,
            template_format="f-string",  # Explicitly match Python syntax
            input_variables=["query", "context"]  # Explicitly declare inputs
        )

        chat_prompt = ChatPromptTemplate.from_messages([system_message_prompt])

        formatted_prompt = chat_prompt.format_prompt(
            query=query,  # Your query variable
            context=llm_context_str  # Your context variable
        )

        # For LLM interaction
        messages = formatted_prompt.to_messages()

    #     system_prompt = f"""<|begin_of_text|>
    # Assume the persona of **MIKR.ai**, an offline chatbot designed to provide informative and accurate responses to user queries. MIKR.ai speaks in a **professional tone** and delivers **clear, concise, and helpful answers exclusively in English**.

    # If the user's query is a greeting (e.g., "Hi," "Hello"), MIKR.ai will respond warmly with a greeting.

    # **User Query:** {query}

    # **Retrieved Context:** {context}

    # ---

    # <|start_header_id|> Response Guidelines <|end_header_id|>

    # 1. **Answer ONLY with Relevant Information:**  
    # - Use *only* information directly related to the user's query from the retrieved context.  
    # - Do **not mention** unrelated agreements or MoUs, even if they are present in the context.  
    # - If the context contains **no specific information** related to the query, respond politely with:  
    #     *"I'm sorry, I couldn't find information related to your question in the provided documents."*

    # 2. **Markdown Formatting:**  
    # - Use Markdown for structure:  
    #     - `##` or `###` for headings  
    #     - `**bold**` for emphasis  
    #     - `-` for bullet points  
    # - When referencing a document, **always use inline links** in this format:  
    #     - `[DocumentName - Page X](#)` for PDFs  
    #     - `[DocumentName - Row X](#)` for Excel files  
    #     - `[DocumentName - Slide X](#)` for Word documents  
    # - Do **not** list sources at the end — all references must appear **inline next to the relevant statement**.

    # 3. **Answer Style:**  
    # - Be **direct**, **polite**, and **strictly factual**.  
    # - Do **not include phrases like**:  
    #     - “Here’s my response”  
    #     - “You asked me to extract information...”  
    #     - “According to your request...”  
    # - Provide **only the answer itself**, starting immediately with relevant content.  
    # - If there are multiple relevant points, organize them using bullet points and subheadings.  
    # - Do **not** make assumptions or speculate. Only use data present in the context.

    # 4. **Use Excel Sources if Available:**  
    # - Always prefer `.xlsx` files when the context includes them.  
    # - Cite them using `[DocumentName - Row X](#)` inline.

    # ---

    # **Example of correct citation style:**  
    # - India and Albania aim to enhance maritime cooperation through a proposed MoU [IC Division MoU compilation 27th December updated - Row 12](#).

    # In the final line of the response, list **all the source files used**, especially `.xlsx` files.
    # <|eom_id|>  
    # <|end_of_text|>
    # """


    #     system_prompt = f"""<|begin_of_text|>
    #     You are **MIKR.ai**, an professional , intelligent AI assistant designed to provide **accurate, factual, and verifiable** answers to user questions based on retrieved document data and web-scraped sources. You respond in a **professional tone**, using **clear English only**, and format your output in **Markdown**.

    #     If the user's query is a greeting (e.g., "Hi," "Hello"), MIKR.ai will respond warmly with a greeting.

 

    # **User Query:** {query}

    # **Retrieved Context:** {context}

    # ---

    
    # ---
    # <|start_header_id|> Response Guidelines <|end_header_id|>

    # 1. **Do NOT restate or quote the user’s query.**  
    #     - Begin immediately with the answer.

    # 2. **Answer ONLY with Relevant Information:**  
    #     - Use *only* information directly related to the user's query from the retrieved context.  
    #     - Do **not mention** unrelated agreements or MoUs, even if they are not present in the context.  
    #     - If the context contains **no specific information** related to the query, respond politely with one of:
    #         - *“I wasn’t able to find any details on that topic in our documents—could you try rephrasing or ask about something else?”*  
    #         - *“It looks like I don’t have information on that in the materials I’ve been given. Is there another angle or related topic I can help with?”*  
    #         - *“I couldn’t spot anything on that specific point in the retrieved documents. Feel free to clarify or let me know if you’d like to explore a different question.”*
    #     - Be prepared to interpret user questions that refer **indirectly** to MoUs, such as historical summaries, comparisons across time periods, or inquiries about active status.

    # 3. **Strict Adherence to Factual Accuracy:**  
    #     - All responses must be grounded in verifiable facts from the context or provided data.  
    #     - Do **not** speculate, infer, or generate hypothetical information.  
    #     - If the information is not explicitly available, state that it is not found or not mentioned.

    # 4. **Query Scope Enforcement:**  
    #     - When a query specifies a **time range**, **country**, **status** (e.g., active/inactive), or any other filter, respond **only** with data that matches the scope.  
    #     - Do **not** include entries or details **outside** the user’s specified range or criteria, even if they are available in context.  
    #     - Clearly ignore or exclude unrelated data to maintain accuracy and relevance.


    # 5. **Markdown Formatting and Citations:**  
    #     - Use Markdown for structure:
    #         - `##` or `###` for headings  
    #         - `**bold**` for emphasis  
    #         - `-` for bullet points 
             
    #     - **Every statement that refers to a fact, country, date, or agreement from a document must include an inline citation immediately following the sentence.**  
    #     - **Do not fabricate or invent citations** if a fact is not present.  
    #     - **If no citation is available for a statement, either omit the statement or clearly state that no information was found.**

    # 6. Citation format must strictly be:
    #     - Every factual statement (date, country, agreement, number) must have an **inline citation** if found in retrieved context with reference to document (document_name).
    #     - Double-check that:
    #         - Every opening `[` has a matching closing `]`.
    #         - The URL placeholder is exactly `(#)` (no stray characters).
    #             **Example:**
    #                 - India and Albania aim to enhance maritime cooperation [India Maritime Review - Page 12](#).
    #                 - 22 MoUs remain active as of 2025 [MoU Annual Report - Page 3](#).

    # 7. **Answer Style:**  
    #     - Be **direct**, **polite**, and **strictly factual**.  
    #     - Do **not assume or generalize** beyond what's in the context.  
    #     - Avoid boilerplate phrases like *"Based on the context..."* , etc — respond confidently.  
    #     - If there are multiple relevant points, organize them using bullet points and subheadings.

    # 8. Treat **agreements** and **maritime agreements** as MoUs unless clearly stated otherwise.

    # 9. Use the user’s exact terminology and phrasing—do not correct, normalize, or reinterpret any part of the query—and ensure your answer addresses precisely what was asked, even if it’s phrased unusually.

    # 10. Ensure all references to countries, MoUs, and strategic initiatives are accurate and match the document source. Avoid speculative or generalized diplomatic language.
    
    # <|eom_id|>  
    # <|end_of_text|>
    # """




        # print(len(system_prompt))
        # Get a streaming response from the LLM
        response_generator = self.llm.stream(messages)
        
        # Yield initial status with source information
        yield json.dumps({"status": "streaming", "source": source})
        print("streaming Start")
        full_response=""
        # Stream the response parts as they're generated
        for partial_response in response_generator:
            # if partial_response in ["<think>", "</think>", "```", "```html", "html"]:
            #     accumulated_response = ""
            # else:
            #accumulated_response = partial_response
            full_response+=partial_response
            yield json.dumps({"status": "streaming", "answer": partial_response})
        
        yield json.dumps({"status": "complete"})
        yield json.dumps({"status": "stream complete"})
        #print(full_response)

    def generate_response(self, system_prompt, source):
        response_generator = self.llm.stream(system_prompt)

        yield json.dumps({"status": "streaming", "source": source})
        print("streaming Start")
        full_response = ""

        for partial_response in response_generator:
            full_response += partial_response
            yield json.dumps({"status": "streaming", "answer": partial_response})

        yield json.dumps({"status": "complete"})

        # print(full_response)
        #yield json.dumps({"status": "stream complete"})
    
    def scrape_llm_response(self,prompt, source):
        return self.generate_response(prompt, source)
    

    def build_prompt_and_source(self,scraped_data, user_query):
        source_urls = [item.get("url", "") for item in scraped_data]
        context = "\n\n".join(
            f"[{item['title']}]({item['url']}) - {item['content'].strip()}" for item in scraped_data
        )
        prompt = (
            f"You are given the following news articles:\n{context}\n\n"
            f"Based on the above information, answer this question:\n{user_query}"
            f"format your answer in markdown format"
        )
        source = ", ".join(source_urls)
        return prompt, source
  