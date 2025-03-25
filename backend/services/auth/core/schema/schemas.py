from datetime import datetime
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
    email : str
    password : str
    fullname: str
    organization: str
    designation: str
    confirm_password : str
    security_question: str
    security_answer: str

class UserResponse(schemas.BaseUser[BeanieObjectId]):
    email : str
    date : datetime = datetime.today()