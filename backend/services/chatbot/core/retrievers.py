import os
from langchain_community.vectorstores import FAISS
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from config.config import chatbotSettings
vectordb_folder = chatbotSettings.vectordb_folder
def load_vector_store(module, embeddings, k):
    
    vectordb = FAISS.load_local(vectordb_folder, embeddings, allow_dangerous_deserialization=True)

    if module == 'DOCUMENTS':
        faiss_retriever = vectordb.as_retriever(search_type="mmr", search_kwargs={"k": k, 'lambda_mult': 0.3})
        regen_faiss_retriever = vectordb.as_retriever(search_type="mmr", search_kwargs={"k": 10, 'lambda_mult': 0.5})
    else:
        faiss_retriever = vectordb.as_retriever(search_type="mmr", search_kwargs={"k": k, 'lambda_mult': 0.3, 'filter': {"module": module}})
        regen_faiss_retriever = vectordb.as_retriever(search_type="mmr", search_kwargs={"k": 10, 'lambda_mult': 0.5, 'filter': {"module": module}})
    
    texts, metadatas = [], []
    for doc_id, doc_info in vectordb.docstore._dict.items():
        if module == 'DOCUMENTS' or doc_info.metadata.get('module') == module:
            texts.append(doc_info.page_content)
            metadatas.append(doc_info.metadata)

    bm25_retriever = BM25Retriever.from_texts(texts, metadatas=metadatas)
    bm25_retriever.k = 10

    return (
        EnsembleRetriever(retrievers=[faiss_retriever, bm25_retriever], weights=[0.8, 0.2]),
        EnsembleRetriever(retrievers=[regen_faiss_retriever, bm25_retriever], weights=[0.7, 0.3])
    )
