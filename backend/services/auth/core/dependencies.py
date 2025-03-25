from fastapi import Depends
from fastapi_users_db_beanie import BeanieUserDatabase
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
import os
from fastapi_users.authentication.strategy.db import AccessTokenDatabase, DatabaseStrategy
from fastapi_users_db_beanie.access_token import BeanieAccessTokenDatabase

from services.auth.core.model.models import AccessToken, RefreshToken, User  
from config.auth import setting
from config.auth import auth_settings

# DATABASE_URL = os.getenv("DATABASE_URL", "mongodb://localhost:27017/")

# client = AsyncIOMotorClient(DATABASE_URL)
# db = client.get_database()

async def get_user_db():
    """Dependency function to yield the User database for FastAPI-Users."""
    yield BeanieUserDatabase(User)

# async def init_db():
#     """Initialize Beanie ODM with the User model."""
#     await init_beanie(database=db, document_models=[User])

async def get_access_token_db():  
    yield BeanieAccessTokenDatabase(AccessToken)

async def get_refresh_token_db():  
    yield BeanieAccessTokenDatabase(RefreshToken)



async def get_database_strategy(
    access_token_db: AccessTokenDatabase[AccessToken] = Depends(get_access_token_db),
) -> DatabaseStrategy:
    return DatabaseStrategy(access_token_db, lifetime_seconds=auth_settings.access_lifetime_sec)


async def get_refresh_database_strategy(
    refresh_token_db: AccessTokenDatabase[RefreshToken] = Depends(get_refresh_token_db),
) -> DatabaseStrategy:
    return DatabaseStrategy(refresh_token_db, lifetime_seconds=auth_settings.refresh_lifetime_sec)


async def initialize():
    print("Database connected:", setting.mongo_db) 