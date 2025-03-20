from pydantic import BaseModel, Field
from typing import Optional
from bson import ObjectId
from datetime import datetime

class MongoMetadata(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None) 
    node_id: str
    file_name: str
    uploaded_at: str
    alfresco_path: str

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}