from typing import Optional
from pydantic import BaseModel
class Item(BaseModel):
    """Request Class for Chatbot query"""
    profile: Optional[str]=None
    question: str
    module: str
    session_id : str

class Cancel(BaseModel):
    """Request Class for Cancel query"""
    session_id: str
class FileRequest(BaseModel):
    filename: str
    label: Optional[str]=None
    position: Optional[int]=None
class KeywordRequest(BaseModel):
    keyword: str
    session_id: Optional[str] = None
    context_suffix: Optional[str] = None
    max_results: Optional[int] = 10
    priority_websites: Optional[list[str]] = ["all"]
    enable_fallback: Optional[bool] = True
    use_question_history: Optional[bool] = True
    num_links: Optional[int] = 3

