from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from bson import ObjectId
from core.dependencies import MONGO_CLIENT, logger, STANDARD_FIELDS, format_metadata_response
# from verify_main import verify_token

router = APIRouter()

class FileMetadataUpdate(BaseModel):
    file_name: Optional[str] = None
    file_type: Optional[str] = None
    file_size: Optional[int] = None
    category: Optional[str] = None
    author: Optional[str] = None
    status: Optional[str] = None
    file_summary: Optional[str] = None
    alfresco_path: Optional[str] = None
    additionalAttributes: Optional[Dict[str, Any]] = None

@router.put("/api/dms/update-data/{file_name}")
async def update_file_metadata_by_name(
    file_name: str,
    update_data: FileMetadataUpdate
):
# async def update_file_metadata_by_name(
#     file_name: str,
#     update_data: FileMetadataUpdate,
#     user = Depends(verify_token)
# ):
    try:
        db = MONGO_CLIENT["alfresco_files"]
        collection = db.files
        
        current_doc = collection.find_one({"file_name": file_name})
        if not current_doc:
            raise HTTPException(status_code=404, detail="File not found")

        update_dict = {"last_updated": datetime.utcnow()}
        
        for field in STANDARD_FIELDS:
            if field != "_id" and getattr(update_data, field, None) is not None:
                update_dict[field] = getattr(update_data, field)
        
        if update_data.additionalAttributes:
            current_additional = {
                k: v for k, v in current_doc.items()
                if k not in STANDARD_FIELDS and not k.startswith("_")
            }
            
            update_dict.update(update_data.additionalAttributes)
        
        result = collection.update_one(
            {"file_name": file_name},
            {"$set": update_dict}
        )
        
        updated_doc = collection.find_one({"_id": current_doc["_id"]})
        return format_metadata_response(updated_doc)

    except Exception as e:
        logger.error(f"Update failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))