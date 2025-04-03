from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from motor.motor_asyncio import AsyncIOMotorClient


BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
ENV_PATH = BASE_DIR / "deployment/envs/auth.env"
# print(ENV_PATH)

class MongoSettings(BaseSettings):
    # mongo_url : str = Field(alias='MONGO_URL_SSL')
    mongo_url : str = Field(alias='MONGO_URL')
    mongo_db : str = Field(alias='MONGO_DB')

    model_config = SettingsConfigDict(env_file=str(ENV_PATH),extra='ignore')

class AuthSettings(BaseSettings):
   
    access_lifetime_sec : int = Field(alias='ACCESS_TOKEN_EXPIRE')
    refresh_lifetime_sec : int = Field(alias='REFRESH_TOKEN_EXPIRE')
    


    secret : str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"

    model_config = SettingsConfigDict(env_file=str(ENV_PATH),extra='ignore')

setting = MongoSettings()
auth_settings = AuthSettings()
# print(setting.mongo_db)
# print(setting.mongo_url)

database = AsyncIOMotorClient(setting.mongo_url)[setting.mongo_db]
# print(database)