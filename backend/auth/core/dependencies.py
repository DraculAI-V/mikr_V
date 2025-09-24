from fastapi import Depends
from fastapi_users_db_beanie import BeanieUserDatabase
from fastapi_users.authentication.strategy.db import AccessTokenDatabase, DatabaseStrategy
from fastapi_users_db_beanie.access_token import BeanieAccessTokenDatabase

from core.model.models import AccessToken, RefreshToken, Role, User, SMUser
from config.config import auth_settings

async def get_user_db():
    """Dependency function to yield the User database for FastAPI-Users."""
    if auth_settings.SM_AUTH:
        yield BeanieUserDatabase(SMUser)
    else:
        yield BeanieUserDatabase(User)


async def get_access_token_db():  
    yield BeanieAccessTokenDatabase(AccessToken)

async def get_refresh_token_db():  
    yield BeanieAccessTokenDatabase(RefreshToken)



async def get_database_strategy(
    access_token_db: AccessTokenDatabase[AccessToken] = Depends(get_access_token_db),
) -> DatabaseStrategy:
    return DatabaseStrategy(access_token_db, lifetime_seconds=auth_settings.ACCESS_LIFETIME_SEC)


async def get_refresh_database_strategy(
    refresh_token_db: AccessTokenDatabase[RefreshToken] = Depends(get_refresh_token_db),
) -> DatabaseStrategy:
    return DatabaseStrategy(refresh_token_db, lifetime_seconds=auth_settings.REFRESH_LIFETIME_SEC)


async def initialize():
    roles = [
        {"name": "Admin", "permissions": ["view", "edit", "delete"]},
        {"name": "Editor", "permissions": ["view", "edit"]},
        {"name": "User", "permissions": ["view"]}
    ]
    # roles = [
    #     Role(name="Admin", permissions=["view", "edit", "delete"]),
    #     Role(name="Editor", permissions=["view", "edit"]),
    #     Role(name="Viewer", permissions=["view"])
    # ] 
    for role_data in roles:
        existing_role = await Role.find_one(Role.name == role_data["name"])
        if not existing_role:
            role = Role(**role_data)
            await role.insert()
            print(f"Inserted role: {role_data['name']}")
        else:
            print(f"Role {role_data['name']} already exists")