from langchain.embeddings.base import Embeddings

# Constants defining the prompts to prefix document and query content.
# These prompts help the model distinguish between embedding a document vs. a query.
DOCUMENT_EMBEDDING_PROMPT = "Represent this document for retrieval: "
# Updated query prompt to be domain specific for official MoUs and government document details.
QUERY_EMBEDDING_PROMPT = "You are searching for official Memoranda of Understanding (MoUs) and government document details. Query: "

class CustomSentenceTransformerEmbeddings(Embeddings):
    """
    Custom embeddings class that wraps a SentenceTransformer model with specialized
    prompting for improved retrieval performance.
    
    This class extends LangChain's Embeddings interface and adds prompt engineering
    to improve the quality of embeddings for both documents and queries. Using different
    prompts for documents vs. queries helps create an asymmetric embedding space that
    better distinguishes between the two roles.
    
    Attributes:
        model: The underlying SentenceTransformer model.
        query_prompt_name (str): Identifier for query prompting.
        document_prompt (str): The prefix to add to document text before embedding.
        query_prompt (str): The prefix to add to query text before embedding.
    """
    def __init__(self, model):
        """
        Initialize the custom embeddings wrapper with a SentenceTransformer model.
        
        Args:
            model: A SentenceTransformer model instance to use for generating embeddings.
        """
        self.model = model
        self.query_prompt_name = "s2p_query"  # Identifier for query prompting
        self.document_prompt = DOCUMENT_EMBEDDING_PROMPT
        self.query_prompt = QUERY_EMBEDDING_PROMPT

    def embed_documents(self, texts):
        """
        Generate embeddings for a list of document texts.
        
        This method adds a document-specific prompt to each text before embedding
        to help the model understand it should create document-oriented embeddings.
        
        Args:
            texts (List[str]): List of document texts to embed.
            
        Returns:
            List[List[float]]: List of embedding vectors (as float lists) for each text.
        """
        # Add document prompt to each text for improved document embeddings.
        prompted_texts = [f"{self.document_prompt}{text}" for text in texts]
        
        # Generate embeddings using the model, processing in batches on CUDA.
        return self.model.encode(
            prompted_texts, 
            batch_size=16,             # Process 16 texts at a time for efficiency.
            show_progress_bar=True,      # Display progress during batch processing.
            device="cuda"                # Use GPU acceleration for faster encoding.
        ).tolist()  # Convert from numpy array to a Python list.

    def embed_query(self, text):
        """
        Generate an embedding for a single query text.
        
        This method adds a query-specific prompt to the text before embedding
        to help the model understand it should create a query-oriented embedding.
        
        Args:
            text (str): The query text to embed.
            
        Returns:
            List[float]: The embedding vector as a list of floats.
        """
        # Add query prompt for better retrieval, ensuring it targets official MoU documents.
        prompted_query = f"{self.query_prompt}{text}"
        
        # Generate and return the query embedding.
        return self.model.encode(
            prompted_query, 
            prompt_name=self.query_prompt_name
        ).tolist()  # Convert from numpy array to a Python list.
