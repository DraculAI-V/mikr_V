from typing import Dict, List, Optional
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

class SourceEntry(BaseModel):
    content: str
    page: int

class ChatResponse(Document):
    profile_id : BeanieObjectId
    module_id : BeanieObjectId
    user_id : BeanieObjectId
    question : str
    q_hash:str
    answer : str
    image: Optional[str] = None
    source: Optional[Dict[str, List[SourceEntry]]] = None
    date : List[date]