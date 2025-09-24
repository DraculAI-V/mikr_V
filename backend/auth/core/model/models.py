from typing import List, Optional
from fastapi_users.db import BeanieBaseUser
from fastapi_users_db_beanie.access_token import BeanieBaseAccessToken
from beanie import Document, PydanticObjectId
from pymongo import ASCENDING, IndexModel

from config.config import auth_settings

class User(BeanieBaseUser, Document):
    email : str
    hashed_password : Optional[str | None ]
    visited: int
    fullname: Optional[str | None]
    organization: Optional[str | None]
    designation: Optional[str | None]
    security_question: Optional[str | None]
    security_answer: Optional[str | None]
    role_id: Optional[PydanticObjectId]

    async def to_serializable_dict(self):
        role = await Role.get(self.role_id) if self.role_id else "USER"
        role_name = role.name if role else None
        return {
            "id": str(self.id),
            "email": self.email,
            "visited": self.visited,
            "fullname": self.fullname,
            "role": role_name,
            "is_active": self.is_active,
            "is_superuser": self.is_superuser,
            "is_verified": self.is_verified,
            "organization": self.organization,
            "designation": self.designation,
        }

class SMUser(Document):
    email: str
    role_id: str
    async def to_serializable_dict(self):
        role = await Role.get(self.role_id) if self.role_id else "USER"
        role_name = role.name if role else None

        return {
            "_id": str(self.id),
            "email": self.email,
            "role": role_name
        }


class Role(Document):
    name: str  
    permissions: List[str]

class AccessToken(BeanieBaseAccessToken,Document):
    class Settings(BeanieBaseAccessToken.Settings):
        indexes = [IndexModel(
                        [("created_at",ASCENDING)],
                        expireAfterSeconds=auth_settings.ACCESS_LIFETIME_SEC
                )]


class RefreshToken(BeanieBaseAccessToken,Document):
    class Settings(BeanieBaseAccessToken.Settings):
        indexes = [IndexModel(
                        [("created_at",ASCENDING)],
                        expireAfterSeconds=auth_settings.REFRESH_LIFETIME_SEC
                )]