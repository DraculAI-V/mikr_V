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
        
        embeddings_model = SentenceTransformer(self.model_name, device='cuda', trust_remote_code=True)
        self.embeddings = CustomSentenceTransformerEmbeddings(embeddings_model)
        
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
        self.chat_histories_local = {}
        self.chat_histories_rag = {}
        
        base_path = chatbotSettings.PDFS_FOLDER
        self.profiles = self.get_profiles(base_path)
        

        self.llm=load_llm(self.model_repo,self.temperature,self.max_len,self.k,self.top_p)
        self.vector_stores = {}
        self.regenerate_vectorstore = {}
        
        for profile in self.profiles:
            self.vector_stores[profile] = {}
            self.regenerate_vectorstore[profile] = {}
            for module in self.profiles[profile]:
                print("loading vector of profile:",profile,"module:",module)
                self.vector_stores[profile][module], self.regenerate_vectorstore[profile][module] = load_vector_store( module, self.embeddings, self.k)
    
    def get_profiles(self, base_path):
        profiles = {}
        for dir1 in os.listdir(base_path):
            dir1_path = os.path.join(base_path, dir1)
            if os.path.isdir(dir1_path):
                second_level_dirs = [dir2 for dir2 in os.listdir(dir1_path) if os.path.isdir(os.path.join(dir1_path, dir2))]
                second_level_dirs.append('DOCUMENTS')
                profiles[dir1] = second_level_dirs
        return profiles
    def retriever_data(self, module, query, regenerate, profile):
        """Fetch relevant documents for a given query using the ensemble retriever."""
        try:
            docs = self.regenerate_vectorstore[profile][module].invoke(query) if regenerate else self.vector_stores[profile][module].invoke(query)
            docs = docs[:self.k]
            
            source_documents = {}
            documents = ""
            for doc in docs:
                documents += doc.page_content
                source_element = os.path.basename(doc.metadata.get('source'))               
                page = doc.metadata.get('page_number', 0)
                if source_element not in source_documents:
                    source_documents[source_element] = []
                source_documents[source_element].append({'content': doc.page_content, 'page': page})
            
            return documents, source_documents
        
        except Exception as e:
            print("Error in retriever_data:", e)
            return "nothing", ["ohh"]
    def updated_llm_ans(self, module, query, regenerate, profile):
        context, source = self.retriever_data(module, query, regenerate, profile)
        
        system_prompt = f"""Assume the persona of **MIKR.ai**, an offline chatbot designed to provide informative and accurate responses to user queries. Sandarbh.ai speaks in a **professional tone** and delivers **clear, concise, and helpful answers exclusively in English**. 

         retrived context {context}
        MIKR.ai should **strictly avoid hallucinating answers** from largely pre-trained data. If the answer is available in the **PDF-trained data and context**, it should provide it. **If the answer is not available in the PDF-trained data and context, MIKR.ai must respond with \"I don't know\" and avoid generating speculative or unrelated information.**
        """
        response_generator = self.llm.stream(system_prompt)
        
        yield json.dumps({"status": "streaming", "source": source})
        
        for partial_response in response_generator:
            if partial_response in ["<think>", "</think>", "```", "```html", "html"]:
                accumulated_response = ""
            else:
                accumulated_response = partial_response
                yield json.dumps({"status": "streaming", "answer": accumulated_response})
        
        yield json.dumps({"status": "complete"})
        yield json.dumps({"status": "stream complete"})

