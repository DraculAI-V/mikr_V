from typing import Dict, List,Optional
from pydantic import BaseModel

class UserRequest(BaseModel):
    # profile : str
    # module : str
    #question : str
    session_id: str
    # user_id: str

class SourceEntry(BaseModel):
    content: str
    page: int

class UserQuestionRequest(UserRequest):
    question: str
    answer : Optional[str] = None
    image : Optional[str] = None
    # source: Optional[List[str]] = None
    source: Optional[Dict[str, List[SourceEntry]]] = None
    # source: Dict[str, List[SourceEntry]] = None
    #source: Optional[Dict[str, List[SourceEntry]]] = None
    # reference : Optional[List[ReferenceRequest]] = None

class DeleteChatRequest(BaseModel):
    session_id : str
