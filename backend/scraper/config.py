from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    HOST: str = Field(alias="HOST")
    PORT: int = Field(alias="PORT")
    DEBUG: bool = Field(alias="DEBUG")
    SESSION_HISTORY_LENGTH: int = Field(alias="SESSION_HISTORY_LENGTH")

    model_config = SettingsConfigDict(extra='ignore')

settings = Settings()