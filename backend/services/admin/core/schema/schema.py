from typing import List,Optional
from pydantic import BaseModel

# class ReferenceRequest(BaseModel):
#     file : str
#     page: int

class UserRequest(BaseModel):
    profile : str
    module : str
    question : str

class UserQuestionRequest(UserRequest):
    answer : Optional[str] = None
    # reference : Optional[List[ReferenceRequest]] = None