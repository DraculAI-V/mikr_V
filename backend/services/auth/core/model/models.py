from typing import List, Optional
from fastapi_users.db import BeanieBaseUser
from fastapi_users_db_beanie.access_token import BeanieBaseAccessToken
from beanie import Document, PydanticObjectId
from pymongo import ASCENDING, IndexModel

from config import auth_settings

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

    async def to_serializable_dict(self):
        role = await Role.get(self.role_id) if self.role_id else "User"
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