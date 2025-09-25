from pydantic import Field 
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from typing import Optional


# Get the absolute path to the project's root directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent

# # Construct the path to the environment file for chatbot settings
ENV_PATH = BASE_DIR / "deployment/envs/chatbotdev.env"
                                                                                                   
print(ENV_PATH)  # Print the environment file path for debugging purposes
class Settings(BaseSettings):
    HOST: str = Field(alias="HOST")
    PORT: int = Field(alias="PORT")
    DEBUG: bool = Field(alias="DEBUG")

    model_config = SettingsConfigDict(extra="ignore")


class ChatbotSettings(BaseSettings):
    """
    Configuration settings for the chatbot service.
    
    This class uses Pydantic's BaseSettings to load configuration values from
    environment variables or the specified .env file. Each setting has a default
    type annotation and is mapped to an environment variable through the alias field.
    
    Attributes:
        MODEL_REPO (str): Repository or path for the LLM model
        TEMPERATURE (float): Temperature parameter for controlling randomness in LLM output
        TOP_P (int): Top-p (nucleus) sampling parameter for controlling token selection
        RP_PENALTY (float): Repetition penalty to discourage repetitive text
        K (int): Number of documents to retrieve in RAG process
        MAX_LEN (int): Maximum length of generated responses
        WORKERS (int): Number of worker processes/threads
        CHAIN_TYPE (str): Type of chain to use for combining retrieval and generation
        MODEL_NAME (str): Name of the embedding model to use
        PDFS_FOLDER (str): Path to the folder containing PDF documents
        vectordb_folder (str): Path to the folder containing vector database files
    """
    # LLM model configuration
  
    MODEL_REPO: str = Field(alias='MODEL_REPO')  # Repository or path for the model
    TEMPERATURE: float = Field(alias='TEMPERATURE')  # Controls randomness (higher = more random)
    TOP_P: float = Field(alias='TOP_P')  # Nucleus sampling parameter (1-100)
    RP_PENALTY: float = Field(alias='RP_PENALTY')  # Penalty for repetitive text
    MAX_LEN: int = Field(alias='MAX_LEN')  # Maximum token length for responses
    
    # Retrieval configuration
    K: int = Field(alias='K')  # Number of documents to retrieve
    K_SCRAPE: int = Field(alias='K_SCRAPE')
    TOKEN_LEN: int = Field(alias='TOKEN_LEN')

    # System configuration
    WORKERS: int = Field(alias='WORKERS')  # Number of worker processes
    
    # Chain and model configuration
    CHAIN_TYPE: str = Field(alias='CHAIN_TYPE')  # Type of LangChain to use
    MODEL_NAME: str = Field(alias='MODEL_NAME')  # Embedding model name/path
    
    # File paths
    PDFS_FOLDER: str = Field(alias='PDFS_FOLDER')  # Path to source PDF documents
    vectordb_folder: str = Field(alias='vectordb_folder')  # Path to vector database files
    BGE_RERANKER_MODEL_PATH: Optional[str] = Field(default=None, alias='BGE_RERANKER_MODEL_PATH')
    SCRAPE_URL: str = Field(alias='SCRAPE_URL')  
    HISTORY_API_URL: str = Field(alias='HISTORY_API_URL') 
    VLLM_BASE_URL: str = Field(alias='VLLM_BASE_URL')
    # Pydantic configuration for environment loading
    model_config = SettingsConfigDict(
        env_file=str(ENV_PATH),  # Path to the environment file
        extra='ignore'  # Ignore extra environment variables not specified in this class
    )

# Create a singleton instance of the settings
# This allows importing the settings from anywhere in the application
chatbotSettings = ChatbotSettings()
settings = Settings()