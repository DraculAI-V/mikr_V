from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


# BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
# ENV_PATH = BASE_DIR / "deployment/envs/auth.env"
# print(ENV_PATH)

class Settings(BaseSettings):
    HOST: str = Field(alias="HOST")
    PORT: int = Field(alias="PORT")
    DEBUG: bool = Field(alias="DEBUG")
    LOG_DIR: str = Field(alias="LOG_DIR")

    model_config = SettingsConfigDict(extra='ignore')

settings = Settings()
