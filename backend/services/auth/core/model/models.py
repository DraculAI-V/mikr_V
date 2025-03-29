from typing import List, Optional
from fastapi_users.db import BeanieBaseUser
from fastapi_users_db_beanie.access_token import BeanieBaseAccessToken
from beanie import Document, PydanticObjectId
from pymongo import ASCENDING, IndexModel

from services.auth.config import auth_settings

class User(BeanieBaseUser, Document):
    email : str
    hashed_password : str
    visited: int
    fullname: str
    organization: str
    designation: str
    security_question: str
    security_answer: str
    role_id: Optional[PydanticObjectId]

class Role(Document):
    name: str  
    permissions: List[str]

class AccessToken(BeanieBaseAccessToken,Document):
    class Settings(BeanieBaseAccessToken.Settings):
        indexes = [IndexModel(
                        [("created_at",ASCENDING)],
                        expireAfterSeconds=auth_settings.access_lifetime_sec
                )]


class RefreshToken(BeanieBaseAccessToken,Document):
    class Settings(BeanieBaseAccessToken.Settings):
        indexes = [IndexModel(
                        [("created_at",ASCENDING)],
                        expireAfterSeconds=auth_settings.refresh_lifetime_sec
                )]