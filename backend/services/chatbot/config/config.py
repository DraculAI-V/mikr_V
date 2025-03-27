from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent
ENV_PATH = BASE_DIR / "deployment/envs/chatbot.env"
print(ENV_PATH)
class ChatbotSettings(BaseSettings):
    MODEL_REPO : str = Field(alias='MODEL_REPO')
    TEMPERATURE : str = Field(alias='TEMPERATURE')
    TOP_P : str = Field(alias='TOP_P')
    RP_PENALTY : str = Field(alias='RP_PENALTY')
    K : str = Field(alias='K')
    MAX_LEN : str = Field(alias='MAX_LEN')
    WORKERS : str = Field(alias='WORKERS')
    CHAIN_TYPE : str = Field(alias='CHAIN_TYPE')
    MODEL_NAME : str = Field(alias='MODEL_NAME')
    PDFS_FOLDER : str = Field(alias='PDFS_FOLDER')
    vectordb_folder : str = Field(alias='vectordb_folder')
    model_config = SettingsConfigDict(env_file=str(ENV_PATH),extra='ignore')

chatbotSettings=ChatbotSettings()