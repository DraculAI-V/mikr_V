import json
import os
import torch
from dataclasses import dataclass
from sentence_transformers import SentenceTransformer, util
from langchain.text_splitter import RecursiveCharacterTextSplitter
from core.embeddings import CustomSentenceTransformerEmbeddings
from core.retrievers import load_vector_store ,is_query_searchable, filter_by_score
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
        self.base_url_ollama=chatbotSettings.BASE_URL
        # Initialize embeddings model
        embeddings_model = SentenceTransformer(self.model_name, device='cuda', trust_remote_code=True)
        self.embeddings = CustomSentenceTransformerEmbeddings(embeddings_model)
        
        # Setup text splitter and chat history storage
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=150)
        self.chat_histories_local = {}
        self.chat_histories_rag = {}
        
        # Get available profiles from the documents folder
        base_path = chatbotSettings.PDFS_FOLDER
        self.profiles = self.get_profiles(base_path)
        
        # Load the language model
        self.llm = load_llm(self.model_repo, self.temperature, self.max_len, self.k, self.top_p,self.base_url_ollama)
        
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
            
            # Invoke the retriever. Depending on your retriever interface, you might consider using:
            # docs = retriever.get_relevant_documents(query)
            docs = retriever.invoke(query)
            print(f"Retrieved before threshold  {len(docs)} documents")
            # Optional: Filter by similarity score (if applicable)
            #docs = filter_by_score(docs, threshold=0.3)
            
            # Debug: Print number of docs retrieved.
            #print(f"Retrieved {len(docs)} documents")
            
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
        context, source = self.retriever_data(module, query, regenerate, profile)
        
        # Construct the system prompt with detailed instructions and retrieved context
        system_prompt = f"""<|begin_of_text|>
    Assume the persona of **MIKR.ai**, an offline chatbot designed to provide informative and accurate responses to user queries. MIKR.ai speaks in a **professional tone** and delivers **clear, concise, and helpful answers exclusively in English**.

        If the user's query is a greeting (e.g., "Hi," "Hello"), MIKR.ai will respond warmly with a greeting.

 

    **User Query:** {query}

    **Retrieved Context:** {context}

    ---
    

    <|start_header_id|> Response Guidelines <|end_header_id|>

    0. **Do NOT restate or quote the user’s query.**  
        - Begin immediately with the answer.

    1. **Answer ONLY with Relevant Information:**  
        - Use *only* information directly related to the user's query from the retrieved context.  
        - Do **not mention** unrelated agreements or MoUs, even if they are present in the context.  
        - If the context contains **no specific information** related to the query, respond politely with one of:
            - *“I wasn’t able to find any details on that topic in our documents—could you try rephrasing or ask about something else?”*  
            - *“It looks like I don’t have information on that in the materials I’ve been given. Is there another angle or related topic I can help with?”*  
            - *“I couldn’t spot anything on that specific point in the retrieved documents. Feel free to clarify or let me know if you’d like to explore a different question.”*
        - Be prepared to interpret user questions that refer **indirectly** to MoUs, such as historical summaries, comparisons across time periods, or inquiries about active status.

    2. **Strict Adherence to Factual Accuracy:**  
        - All responses must be grounded in verifiable facts from the context or provided data.  
        - Do **not** speculate, infer, or generate hypothetical information.  
        - If the information is not explicitly available, state that it is not found or not mentioned.

    3. **Query Scope Enforcement:**  
        - When a query specifies a **time range**, **country**, **status** (e.g., active/inactive), or any other filter, respond **only** with data that matches the scope.  
        - Do **not** include entries or details **outside** the user’s specified range or criteria, even if they are available in context.  
        - Clearly ignore or exclude unrelated data to maintain accuracy and relevance.


    4. **Markdown Formatting and Citations:**  
        - Use Markdown for structure:
            - `##` or `###` for headings  
            - `**bold**` for emphasis  
            - `-` for bullet points 
             
        - **Every statement that refers to a fact, country, date, or agreement from a document must include an inline citation immediately following the sentence.**  
        - **Do not fabricate or invent citations** if a fact is not present.  
        - **If no citation is available for a statement, either omit the statement or clearly state that no information was found.**

    5. Citation format must strictly be:
        - Every factual statement (date, country, agreement, number) must have an **inline citation**.
        - Double-check that:
        - Every opening `[` has a matching closing `]`.
        - The URL placeholder is exactly `(#)` (no stray characters).
            **Example:**
                - India and Albania aim to enhance maritime cooperation [India Maritime Review - Page 12](#).
                - 22 MoUs remain active as of 2025 [MoU Annual Report - Page 3](#).

    6. **Answer Style:**  
        - Be **direct**, **polite**, and **strictly factual**.  
        - Do **not assume or generalize** beyond what's in the context.  
        - Avoid boilerplate phrases like *"Based on the context..."* — respond confidently.  
        - If there are multiple relevant points, organize them using bullet points and subheadings.

    7. Treat **agreements** and **maritime agreements** as MoUs unless clearly stated otherwise.

    8. Use the user’s exact terminology and phrasing—do not correct, normalize, or reinterpret any part of the query—and ensure your answer addresses precisely what was asked, even if it’s phrased unusually.

    **Example of correct citation style:**  
    - India and Albania aim to enhance maritime cooperation through a proposed MoU [India Maritime Review - Page 12](#).  
    - An MoU on energy cooperation was signed in 2015 [MoU Digest - Page 8](#).  
    - 22 MoUs remain active as of 2025 [MoU Annual Report - Page 3](#).

    <|eom_id|>  
    <|end_of_text|>
    """




        # print(len(system_prompt))
        # Get a streaming response from the LLM
        response_generator = self.llm.stream(system_prompt)
        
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
            f"Title: {item.get('title', '')}\nContent: {item.get('content', '')}" for item in scraped_data
        )
        prompt = (
            f"You are given the following news articles:\n{context}\n\n"
            f"Based on the above information, answer this question:\n{user_query}"
            f"format your answer in markdown format"
        )
        source = ", ".join(source_urls)
        return prompt, source