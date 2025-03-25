from pydantic import BaseModel, Field
from typing import Optional
from bson import ObjectId
from datetime import datetime

class MongoMetadata(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None) 
    node_id: str
    file_name: str
    file_type: str
    file_size: int
    category: str
    author: str
    status: str
    file_summary: Optional[str] = None
    uploaded_at: str
    alfresco_path: str
    # mime_type: str

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}






# class MongoMetadata(BaseModel):
#     id: Optional[str] = Field(alias="_id", default=None) 
#     node_id: str
#     file_name: str
#     uploaded_at: str
#     alfresco_path: str