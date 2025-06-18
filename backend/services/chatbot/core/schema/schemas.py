from typing import Optional
from pydantic import BaseModel
class Item(BaseModel):
    """Request Class for Chatbot query"""
    profile: Optional[str]=None
    question: str
    module: str
    session_id : str
class FileRequest(BaseModel):
    filename: str
    label: Optional[str]=None
    position: Optional[int]=None
class KeywordRequest(BaseModel):
    keyword: str
    session_id: str
