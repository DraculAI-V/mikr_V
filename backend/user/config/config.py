from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from motor.motor_asyncio import AsyncIOMotorClient
from pathlib import Path


# BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
# ENV_PATH = BASE_DIR / "deployment/envs/user.env"
# print(ENV_PATH)

class Settings(BaseSettings):
    HOST: str = Field(alias="HOST")
    PORT: int = Field(alias="PORT")
    DEBUG: bool = Field(alias="DEBUG")

    model_config = SettingsConfigDict(extra='ignore')

class MongoSettings(BaseSettings):
    # mongo_url : str = Field(alias='MONGO_URL_SSL')
    MONGO_URL: str = Field(alias='MONGO_URL')
    MONGO_DB : str = Field(alias='MONGO_DB')

    model_config = SettingsConfigDict(extra='ignore')

class FileSettings(BaseSettings):
    pdfs_path : str = Field(alias='PDFS_FOLDER')

    model_config = SettingsConfigDict(extra='ignore')

settings = Settings()

mongo_settings = MongoSettings()
file_settings = FileSettings()

database = AsyncIOMotorClient(mongo_settings.MONGO_URL)[mongo_settings.MONGO_DB]