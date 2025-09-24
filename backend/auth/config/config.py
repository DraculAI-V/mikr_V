from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from motor.motor_asyncio import AsyncIOMotorClient


# BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
# ENV_PATH = BASE_DIR / "deployment/envs/auth.env"
# print(ENV_PATH)

class Settings(BaseSettings):
    HOST: str = Field(alias="HOST")
    PORT: int = Field(alias="PORT")
    DEBUG: bool = Field(alias="DEBUG")

    model_config = SettingsConfigDict(extra='ignore')

class MongoSettings(BaseSettings):
    # mongo_url : str = Field(alias='MONGO_URL_SSL')
    MONGO_URL : str = Field(alias='MONGO_URL')
    MONGO_DB : str = Field(alias='MONGO_DB')

    model_config = SettingsConfigDict(extra='ignore')

class AuthSettings(BaseSettings):
    SM_AUTH: bool = Field(alias="SM_AUTH")
    
    ACCESS_LIFETIME_SEC: int = Field(alias='ACCESS_TOKEN_EXPIRE')
    REFRESH_LIFETIME_SEC: int = Field(alias='REFRESH_TOKEN_EXPIRE')
    
    SECRET: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"

    model_config = SettingsConfigDict(extra='ignore')
class UrlSettings(BaseSettings):
    SM_GET_TOKENS_URL: str = Field(alias="SM_GET_TOKENS_URL")
    SM_VERIFY_TOKEN_URL: str = Field(alias="SM_VERIFY_TOKEN_URL")
    SM_REFRESH_TOKEN_URL: str = Field(alias="SM_VERIFY_TOKEN_URL")
    MIKR_FRONTEND_URL: str = Field(alias="MIKR_FRONTEND_URL")
    LOGGING_URL: str = Field(alias="LOGGING_URL")
    
    
    model_config = SettingsConfigDict(extra='ignore')

mongo_settings = MongoSettings()
auth_settings = AuthSettings()
url_settings = UrlSettings()
settings = Settings()

database = AsyncIOMotorClient(mongo_settings.MONGO_URL)[mongo_settings.MONGO_DB]
# print(database)