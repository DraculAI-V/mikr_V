import os
from langchain_community.vectorstores import FAISS
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from config.config import chatbotSettings
import string

# Path to the folder containing vector database files
vectordb_folder = chatbotSettings.vectordb_folder

def load_vector_store(module, embeddings, k):
    """
    Load and configure vector stores with an ensemble retriever for a specified module.

    This function creates an ensemble retriever combining:
    - FAISS for semantic (vector) similarity search.
    - BM25 for keyword matching.

    Args:
        module (str): The module name to filter documents by (or 'DOCUMENTS' for all).
        embeddings (CustomSentenceTransformerEmbeddings): The embedding model to use.
        k (int): Number of documents to retrieve.

    Returns:
        EnsembleRetriever: An ensemble retriever optimized for normal queries.
    """
    # Load the FAISS vector database with the provided embeddings
    vectordb = FAISS.load_local(vectordb_folder, embeddings, allow_dangerous_deserialization=True)

    # Configure the FAISS retriever: use a filter if a specific module is provided.
    if module == 'DOCUMENTS':
        faiss_retriever = vectordb.as_retriever(
            search_type="mmr", 
            search_kwargs={"k": k, "lambda_mult": 0.95}  # Lower lambda for more diversity , More lambda for more relevance
        )
    else:
        faiss_retriever = vectordb.as_retriever(
            search_type="mmr", 
            search_kwargs={"k": k, "lambda_mult": 0.95 ,"filter": {"module": module}}
        )

    # Extract texts and metadata for BM25 retriever (for keyword-based matching)
    texts, metadatas = [], []
    for doc_id, doc_info in vectordb.docstore._dict.items():
        if module == 'DOCUMENTS' or doc_info.metadata.get('module') == module:
            print('module', module)
            texts.append(doc_info.page_content)
            metadatas.append(doc_info.metadata)

    retrievers = [faiss_retriever]
    weights = [0.8]

    # ✅ Only add BM25 if there are valid documents
    # if texts:
        
    #     bm25_retriever = BM25Retriever.from_texts(texts, metadatas=metadatas ,k1=1.5,b=0.75)
    #     bm25_retriever.k = k
    #     retrievers.append(bm25_retriever)
    #     if module == 'DOCUMENTS':
    #         weights.append(0.2)
    #     else:
    #         weights = [0.7, 0.3]

    standard_retriever = EnsembleRetriever(
        retrievers=retrievers
    )
    return standard_retriever

def is_query_searchable(query: str) -> bool:
    """
    Enhanced query validation with better intent detection and edge case handling.
    """
    # Expanded blocklist with common non-searchable patterns
    generic_phrases = [
        "hi", "hello", "hey", "how are you", "good morning", "good afternoon",
        "what's up", "who are you", "thank you", "thanks", "ok", "okay",
        "what you can do", "undefined", "n/a", "not applicable", "test", 
        "testing", "hello?", "hi?", "hey?", "no", "yes", "okay"
    ]
    
    # Enhanced normalization
    normalized = query.strip().lower()
    normalized = normalized.translate(str.maketrans('', '', string.punctuation))
    normalized = ' '.join(normalized.split())  # Remove extra whitespace
    
    # Check against partial matches in blocklist
    if any(phrase in normalized for phrase in generic_phrases):
        return False
    
    # Improved length validation
    min_length = 6  # Characters
    min_words = 2   # Meaningful terms
    
    # Check for minimum substantial content
    if len(normalized) < min_length or len(normalized.split()) < min_words:
        return False
    
    # Check for meaningful content using heuristics
    meaningful_chars = sum(c.isalnum() for c in normalized)
    if meaningful_chars / len(normalized) < 0.7:  # 70% meaningful characters
        return False
    
    return True
# def is_query_searchable(query: str) -> bool:
#     """
#     Determines if the query is valid for document search.
#     Filters out greetings, generic phrases, and overly short or unclear queries.
#     """
#     generic_phrases = [
#         "hi", "hello", "hey", "how are you", "good morning",
#         "what's up", "who are you", "thank you", "thanks", "ok","what you can do"
#     ]
    
#     # Normalize: trim, lowercase, remove punctuation
#     normalized = query.strip().lower()
#     normalized = normalized.translate(str.maketrans('', '', string.punctuation))
    
#     # Check against generic phrases
#     for phrase in generic_phrases:
#         if normalized == phrase or normalized.startswith(phrase + " "):
#             return False
    
#     # Check if query is too short or meaningless
#     # Require at least 2 words or 1 word with 4+ letters
#     words = normalized.split()
#     if len(words) < 2 and len(normalized) < 4:
#         return False
    
#     return True
# (Optional) Similarity score filtering
def filter_by_score(docs, threshold):
    """
    Filter out documents whose similarity score (if available) is below the threshold.
    Additionally, print the similarity score and source (if available) for each document.
    
    Args:
        docs (list): List of document objects.
        threshold (float): Minimum acceptable similarity score.
        
    Returns:
        list: Filtered list of document objects that meet the threshold.
    """
    print("in filter")
    filtered_docs = []
    for doc in docs:
        # Retrieve the score, defaulting to 1.0 if not available
        score = getattr(doc, "score", 1.0)
        # Optionally print out the document's source and its score
        source = doc.metadata.get("source", "Unknown Source")
        print(f"Doc from [{source}] has score: {score}")
        if score >= threshold:
            filtered_docs.append(doc)
    return filtered_docs
def short_query_(query: str) -> bool:
    query = query.strip().lower()
    return len(query.split()) >= 3 and any(char.isalpha() for char in query)

#/media/ailab/DATA2/saurav/mikrProject/backend