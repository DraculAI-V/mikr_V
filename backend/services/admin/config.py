from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from motor.motor_asyncio import AsyncIOMotorClient


BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
ENV_PATH = BASE_DIR / "deployment/envs/admin.env"
# print(ENV_PATH)

class MongoSettings(BaseSettings):
    # mongo_url : str = Field(alias='MONGO_URL_SSL')
    mongo_url : str = Field(alias='MONGO_URL')
    mongo_db : str = Field(alias='MONGO_DB')

    model_config = SettingsConfigDict(env_file=str(ENV_PATH),extra='ignore')

setting = MongoSettings()

database = AsyncIOMotorClient(setting.mongo_url)[setting.mongo_db]