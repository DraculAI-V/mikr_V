from pydantic import Field
from langchain.schema import BaseRetriever, Document
from langchain_community.vectorstores import FAISS
from typing import Any, List, Optional
from config.config import chatbotSettings

vectordb_folder = chatbotSettings.vectordb_folder

class MapReduceRetriever(BaseRetriever):
    """Custom map-reduce retriever with proper Pydantic fields"""
    
    vectordb: Any = Field(...)
    module: str = Field(default="DOCUMENTS")
    k: int = Field(default=5)
    chunk_size: int = Field(default=512, gt=0)

    class Config:
        arbitrary_types_allowed = True

    def _split_query(self, query: str) -> List[str]:
        """Split query into conceptual chunks"""
        return [query[i:i+self.chunk_size] for i in range(0, len(query), self.chunk_size)]

    def _get_relevant_documents(self, query: str) -> List[Document]:
        """Main retrieval method"""
        chunk_results = []
        for chunk in self._split_query(query):
            retriever = self.vectordb.as_retriever(
                search_type="mmr",
                search_kwargs={
                    "k": self.k * 2,
                    "lambda_mult": 0.7,
                    "filter": {"module": self.module} if self.module != 'DOCUMENTS' else {}
                }
            )
            chunk_results.extend(retriever.invoke(chunk))
        
        seen = set()
        unique_docs = []
        for doc in chunk_results:
        # Get score from metadata with fallback
            score = doc.metadata.get('score', 0.0)
            
            doc_hash = hash(doc.page_content + str(doc.metadata))
            if doc_hash not in seen:
                seen.add(doc_hash)
                # Store score in metadata for access
                doc.metadata['retriever_score'] = score
                unique_docs.append(doc)
        
        # Sort using metadata score with fallback
            return sorted(
                [doc for doc in unique_docs if doc.metadata.get('retriever_score', 0) > 0.65],
                key=lambda x: x.metadata.get('retriever_score', 0),
                reverse=True
            )[:self.k]

def load_vector_store(module: str, embeddings: Any, k: int = 5) -> MapReduceRetriever:
    """Initialize the map-reduce retriever with proper Pydantic validation"""
    vectordb = FAISS.load_local(vectordb_folder, embeddings, allow_dangerous_deserialization=True)
    return MapReduceRetriever(vectordb=vectordb, module=module, k=k)
