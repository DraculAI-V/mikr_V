from langchain_core.embeddings import Embeddings # Updated import path
from sentence_transformers import SentenceTransformer # Assuming this is how you get the 'model'
from typing import List, Optional

# Instruction specifically for BGE query embeddings
BGE_QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "

class CustomBGEEmbeddings(Embeddings): # Renamed for clarity
    """
    Custom embeddings class for BAAI BGE models (e.g., bge-large-en-v1.5)
    using SentenceTransformer.

    This class adapts to the specific needs of BGE models for query embedding
    and provides options for normalization.
    """
    def __init__(
        self,
        model: SentenceTransformer, # Expects an already initialized SentenceTransformer model
        normalize_embeddings: bool = True,
        # BGE Query instruction can be overridden if needed, but defaults to the standard one
        bge_query_instruction: Optional[str] = BGE_QUERY_INSTRUCTION,
        batch_size: int = 16,
        show_progress_bar: bool = True
    ):
        """
        Initialize the BGE embeddings wrapper.

        Args:
            model: An initialized SentenceTransformer model instance (e.g., BAAI/bge-large-en-v1.5 loaded).
            normalize_embeddings: Whether to normalize embeddings. Crucial for cosine similarity.
            bge_query_instruction: The specific instruction to prepend to queries for BGE models.
                                   Set to None or "" to attempt using sentence-transformers'
                                   `prompt_name="query"` or if no instruction is needed.
            batch_size: Batch size for encoding document embeddings.
            show_progress_bar: Whether to show a progress bar for document embeddings.
        """
        self.model = model
        self.normalize_embeddings = normalize_embeddings
        self.bge_query_instruction = bge_query_instruction
        self.batch_size = batch_size
        self.show_progress_bar = show_progress_bar

        # Device should ideally be handled when 'model' is initialized.
        # We assume the passed 'model' is already on the desired device.

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of document texts.
        For BGE models, typically no special prompt is prepended to documents.
        """
        embeddings = self.model.encode(
            texts,
            batch_size=self.batch_size,
            show_progress_bar=self.show_progress_bar,
            normalize_embeddings=self.normalize_embeddings, # Apply normalization
            convert_to_tensor=False # Get numpy arrays, then convert to list
        )
        return embeddings.tolist()

    def embed_query(self, text: str) -> List[float]:
        """
        Generate an embedding for a single query text.
        For BGE models, this involves prepending a specific instruction or using
        `prompt_name="query"` if supported by the sentence-transformer model wrapper.
        """
        query_to_encode = text
        encode_kwargs = {
            "normalize_embeddings": self.normalize_embeddings, # Apply normalization
            "convert_to_tensor": False
        }

        used_prompt_name_successfully = False

        # Attempt 1: Use sentence-transformers' built-in `prompt_name="query"`
        # This is the cleaner way if the SentenceTransformer model wrapper for BGE supports it.
        # Check if `encode` method accepts `prompt_name`
        if 'prompt_name' in self.model.encode.__code__.co_varnames:
            try:
                # print("Attempting to use prompt_name='query' for BGE query.")
                embedding = self.model.encode(text, prompt_name="query", **encode_kwargs)
                used_prompt_name_successfully = True
            except Exception as e:
                # print(f"Warning: Using prompt_name='query' failed for BGE: {e}. Falling back.")
                pass # Fall through to manual prepending

        # Attempt 2: Manually prepend the BGE query instruction
        if not used_prompt_name_successfully and self.bge_query_instruction:
            # print(f"Info: Manually prepending BGE query instruction: '{self.bge_query_instruction}'")
            query_to_encode = f"{self.bge_query_instruction}{text}"
            embedding = self.model.encode(query_to_encode, **encode_kwargs)
        # Attempt 3: No `prompt_name` worked, no specific instruction provided (fallback)
        elif not used_prompt_name_successfully:
            # print("Warning: No BGE query instruction applied. Encoding raw query.")
            embedding = self.model.encode(text, **encode_kwargs)
        # If used_prompt_name_successfully was True, embedding is already set and no further action needed.

        return embedding.tolist()