from datetime import datetime
from typing import Optional
from beanie import BeanieObjectId
from pydantic import BaseModel
from fastapi_users import schemas
from fastapi_users.schemas  import CreateUpdateDictModel



class Credentials(BaseModel):
    username: str
    password: str

class UserRead(schemas.BaseUser[BeanieObjectId]):
    email : str

class UserCreate(CreateUpdateDictModel):
    email : Optional[str | None]
    password : Optional[str | None]
    fullname: Optional[str | None] 
    organization: Optional[str | None] 
    designation: Optional[str | None]
    confirm_password : Optional[str | None]
    security_question: Optional[str | None]
    security_answer: Optional[str | None]

class UserResponse(schemas.BaseUser[BeanieObjectId]):
    email : str
    date : datetime = datetime.today()