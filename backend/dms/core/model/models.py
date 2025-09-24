from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from bson import ObjectId
from beanie import Document
from datetime import datetime

class MongoMetadata(Document):
    node_id: str
    file_name: str
    file_type: str
    file_size: Optional[int] = None 
    category: Optional[str] = Field(default=None)
    author: Optional[str] = Field(default=None)
    status: Optional[str] = Field(default=None)
    file_summary: Optional[str] = Field(default=None)
    uploaded_at: str
    alfresco_path: str
    last_updated: Optional[datetime] = None

    additionalAttributes: Optional[Dict[str, Any]] = Field(default_factory=dict)

    class Settings:
        name = "files"


# class MongoMetadata(Document):
#     id: Optional[str] = Field(alias="_id", default=None) 
#     node_id: str
#     file_name: str
#     file_type: str
#     file_size: int
#     category: str
#     author: str
#     status: str
#     file_summary: Optional[str] = None
#     uploaded_at: str
#     alfresco_path: str
#     # mime_type: str

#     class Config:
#         populate_by_name = True
#         arbitrary_types_allowed = True
#         json_encoders = {ObjectId: str}



class FolderMetadata(Document):
    node_id: str
    folder_name: str
    created_at: datetime

    class Settings:
        name = "folders"