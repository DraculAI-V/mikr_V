from typing import List
from datetime import date
from beanie import Document, BeanieObjectId
from pydantic import BaseModel

class Modules(Document):
    name: str
    profile_id:BeanieObjectId

class Profiles(Document):
    name: str
    modules_id: List[BeanieObjectId]

# class Reference(BaseModel):
#     file : str
#     page : int
#     class Settings:
#         exclude = [["id", "revision_id"]]

class ChatResponse(Document):
    profile_id : BeanieObjectId
    module_id : BeanieObjectId
    user_id : BeanieObjectId
    question : str
    q_hash:str
    answer : str
    # reference : List[Reference]
    date : List[date]