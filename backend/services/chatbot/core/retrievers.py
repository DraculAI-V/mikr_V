import os
from langchain_community.vectorstores import FAISS
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from config.config import chatbotSettings

# Path to the folder containing vector database files
vectordb_folder = chatbotSettings.vectordb_folder

def load_vector_store(module, embeddings, k):
    """
    Load and configure vector stores with appropriate retrievers for a specified module.
    
    This function creates two ensemble retrievers:
    1. A standard retriever for normal queries
    2. A regeneration retriever with different weights for follow-up questions
    
    Both retrievers combine:
    - FAISS vector similarity search (for semantic matching)
    - BM25 sparse retrieval (for keyword matching)
    
    Args:
        module (str): The module name to filter documents by (or 'DOCUMENTS' for all)
        embeddings (CustomSentenceTransformerEmbeddings): The embedding model to use
        k (int): Number of documents to retrieve
        
    Returns:
        tuple: (standard_retriever, regeneration_retriever)
            - standard_retriever: EnsembleRetriever optimized for initial queries
            - regeneration_retriever: EnsembleRetriever with different weights for follow-ups
    """
    # Load the FAISS vector database with the provided embeddings
    vectordb = FAISS.load_local(vectordb_folder, embeddings, allow_dangerous_deserialization=True)

    # Configure FAISS retrievers differently based on whether filtering by module
    if module == 'DOCUMENTS':
        # For 'DOCUMENTS' module, retrieve from all documents (no filtering)
        # MMR (Maximum Marginal Relevance) balances relevance with diversity
        faiss_retriever = vectordb.as_retriever(
            search_type="mmr", 
            search_kwargs={"k": k, 'lambda_mult': 0.9}  # Lower lambda emphasizes diversity more
        )
        # Regeneration retriever has higher lambda value, preferring relevance over diversity
        regen_faiss_retriever = vectordb.as_retriever(
            search_type="mmr", 
            search_kwargs={"k": k, 'lambda_mult': 0.5}
        )
    else:
        # For specific modules, filter documents by the module name
        faiss_retriever = vectordb.as_retriever(
            search_type="mmr", 
            search_kwargs={"k": k, 'lambda_mult': 0.9, 'filter': {"module": module}}
        )
        regen_faiss_retriever = vectordb.as_retriever(
            search_type="mmr", 
            search_kwargs={"k": k, 'lambda_mult': 0.5, 'filter': {"module": module}}
        )
    
    # Extract texts and metadata for BM25 retriever
    # This retriever works on keyword matching rather than embeddings
    texts, metadatas = [], []
    for doc_id, doc_info in vectordb.docstore._dict.items():
        # Only include documents from the specified module (or all if module is 'DOCUMENTS')
        if module == 'DOCUMENTS' or doc_info.metadata.get('module') == module:
            texts.append(doc_info.page_content)
            metadatas.append(doc_info.metadata)

    # Create BM25 retriever from extracted texts and metadata
    bm25_retriever = BM25Retriever.from_texts(texts, metadatas=metadatas)
    bm25_retriever.k = 1  # BM25 retriever will return top 10 matches
    
    # Create and return two ensemble retrievers with different weighting schemes:
    # 1. Standard retrieval: 80% FAISS (semantic) + 20% BM25 (keyword)
    # 2. Regeneration retrieval: 70% FAISS (semantic) + 30% BM25 (keyword)
    #    - This gives slightly more weight to keyword matching for follow-up queries
    return (
        # EnsembleRetriever(retrievers=[faiss_retriever, bm25_retriever], weights=[1.0, 0.0]),
        EnsembleRetriever(retrievers=[faiss_retriever]),

        EnsembleRetriever(retrievers=[regen_faiss_retriever, bm25_retriever], weights=[0.7, 0.3])
    )
