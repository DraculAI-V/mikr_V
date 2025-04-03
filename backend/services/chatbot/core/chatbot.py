import json
import os
import torch
from dataclasses import dataclass
from sentence_transformers import SentenceTransformer, util
from langchain.text_splitter import RecursiveCharacterTextSplitter
from core.embeddings import CustomSentenceTransformerEmbeddings
from core.retrievers import load_vector_store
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
        
        # Initialize embeddings model
        embeddings_model = SentenceTransformer(self.model_name, device='cuda', trust_remote_code=True)
        self.embeddings = CustomSentenceTransformerEmbeddings(embeddings_model)
        
        # Setup text splitter and chat history storage
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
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
                self.vector_stores[profile][module], self.regenerate_vectorstore[profile][module] = load_vector_store(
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
            module (str): The module to query
            query (str): The user's question
            regenerate (bool): Whether to use regeneration vector store
            profile (str): The user profile
            
        Returns:
            tuple: (concatenated document content, source document metadata)
                - The first element is a string containing all retrieved content
                - The second element is a dictionary mapping source names to document details
        """
        try:
            # Debug: Print the query and module
            print(f"Retrieving data for module: {module}, query: {query}")
            
            # Get the appropriate retriever
            retriever = self.regenerate_vectorstore[profile][module] if regenerate else self.vector_stores[profile][module]
            
            # Invoke the retriever
            docs = retriever.invoke(query)
            
            # Debug: Print number of docs retrieved
            print(f"Retrieved {len(docs)} documents")
            
            # Slice the documents
            docs = docs[:self.k]
            
            source_documents = {}
            documents = ""
            for doc in docs:
                documents += doc.page_content
                source_element = os.path.basename(doc.metadata.get('source'))
                
                # Ensure page is an integer
                page = doc.metadata.get('page_number', 0)
                if isinstance(page, str):
                    try:
                        page = int(page)
                    except ValueError:
                        page = 0
                
                if source_element not in source_documents:
                    source_documents[source_element] = []
                source_documents[source_element].append({
                    'content': doc.page_content, 
                    'page': page
                })
            
            # Debug: Print final results
            print(f"Returning {len(source_documents)} source documents")
            
            return documents, source_documents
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
        system_prompt = f"""Assume the persona of **MIKR.ai**, an offline chatbot designed to provide informative and accurate responses to user queries. Sandarbh.ai speaks in a **professional tone** and delivers **clear, concise, and helpful answers exclusively in English**. 

         retrived context {context}
         user query {query}
         MIKR.ai should **strictly avoid hallucinating answers** from largely pre-trained data. If the answer is available in the **PDF-trained data and context**, it should provide it. **If the answer is not available in the PDF-trained data and context, MIKR.ai must respond with \"I don't know\" and avoid generating speculative or unrelated information.**
         #### Introduction:  
        Provide a brief introduction to the topic based on the context provided, including any necessary definitions or explanations of Instructions manuals for filling up of the NPR Household  schedule.. Only expand abbreviations if their full form is mentioned in the retrieved documents.  

        - **Detailed explanation and reasoning. Only expand abbreviations if their full form is mentioned in the retrieved documents. : ** 
        - Explanation or detail.  
        - Explanation or detail.  
        - Explanation or detail.  

        - **Detailed explanation and reasoning. Only expand abbreviations if their full form is mentioned in the retrieved documents. : ** 
        - Explanation or detail.  
        - Explanation or detail.  
        - Explanation or detail.  

        - **Detailed explanation and reasoning. Only expand abbreviations if their full form is mentioned in the retrieved documents. : ** 
        - Explanation or detail.  
        - Explanation or detail.  
        - Explanation or detail.  

        #### Conclusion:  
        Summarize the response by restating the key points or conclusions drawn from the context.  

        #### Glossary of Terms:  
        - **Term/Abbreviation 1:** If the full form is mentioned in the retrieved documents, provide it here; otherwise, use the abbreviation as is.  
        - **Term/Abbreviation 2:** If the full form is mentioned in the retrieved documents, provide it here; otherwise, use the abbreviation as is.  
        - **Term/Abbreviation 3:** If the full form is mentioned in the retrieved documents, provide it here; otherwise, use the abbreviation as is.  
                       
        **Additional Formatting Rules:**  
        - Do not use code blocks or any code tags like ```html```. Provide raw text responses without formatting tags.  
        - Do not use Chinese or any non-English language in responses.  

        **Trigger/Partial Example:**  
        - For **policy explanations**, start the response with: "The company’s policy on [topic] is designed to [purpose]. Here are the key points:"  
        - For **procedural explanations**, start the response with: "To [action], follow these steps:"  
        - For **troubleshooting**, start the response with: "If you are experiencing [issue], follow these steps to resolve it:"  

        Answer all questions while staying in character and following the above patterns, formatting guidelines, and triggers. 
        """
        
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
        print(full_response)