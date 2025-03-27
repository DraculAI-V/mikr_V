from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from bson import ObjectId
from services.dms.core.dependencies import MONGO_CLIENT, logger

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

@router.put("/update-data/{file_name}")
async def update_file_metadata_by_name(
    file_name: str,
    update_data: FileMetadataUpdate
):
    try:
        db = MONGO_CLIENT["alfresco_files"]
        collection = db["files"]
        
        # First find the current document
        current_doc = collection.find_one({"file_name": file_name})
        if not current_doc:
            raise HTTPException(
                status_code=404,
                detail=f"File with name '{file_name}' not found"
            )

        # Build update dictionary
        update_dict = {}
        
        # Handle file rename specially
        new_filename = update_data.file_name
        if new_filename and new_filename != file_name:
            update_dict["file_name"] = new_filename

        # Standard fields
        if update_data.file_type is not None:
            update_dict["file_type"] = update_data.file_type
        if update_data.file_size is not None:
            update_dict["file_size"] = update_data.file_size
        if update_data.category is not None:
            update_dict["category"] = update_data.category
        if update_data.author is not None:
            update_dict["author"] = update_data.author
        if update_data.status is not None:
            update_dict["status"] = update_data.status
        if update_data.file_summary is not None:
            update_dict["file_summary"] = update_data.file_summary
        if update_data.alfresco_path is not None:
            update_dict["alfresco_path"] = update_data.alfresco_path
        
        # Additional custom fields
        if update_data.additionalAttributes:
            for field, value in update_data.additionalAttributes.items():
                update_dict[field] = value
        
        if not update_dict:
            raise HTTPException(
                status_code=400,
                detail="No fields provided for update"
            )
        
        # Add last_updated timestamp
        update_dict["last_updated"] = datetime.utcnow()
        
        # Perform the update (using original filename in query)
        result = collection.update_one(
            {"file_name": file_name},
            {"$set": update_dict}
        )
        
        if result.modified_count == 0:
            raise HTTPException(
                status_code=500,
                detail="Update operation failed - no documents modified"
            )
        
        # Return the updated document
        updated_doc = collection.find_one({"file_name": new_filename if new_filename else file_name})
        if not updated_doc:
            raise HTTPException(
                status_code=500,
                detail="Updated document could not be retrieved"
            )
            
        # Convert ObjectId to string
        updated_doc["_id"] = str(updated_doc["_id"])
        
        return {
            "message": "Metadata updated successfully",
            "updated_fields": list(update_dict.keys()),
            "document": updated_doc
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error updating metadata for file '{file_name}': {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Metadata update failed: {str(e)}"
        )