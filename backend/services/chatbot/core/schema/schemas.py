from typing import Optional
from pydantic import BaseModel
class Item(BaseModel):
    """Request Class for Chatbot query"""
    profile: Optional[str]=None
    question: str
    module: str
