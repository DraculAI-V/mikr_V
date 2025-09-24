from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime, timezone
from bson import ObjectId
import requests
from core.model.models import MongoMetadata
from core.dependencies import logger, STANDARD_FIELDS, METADATA_LOGGING_URL, format_db_document_direct
from verify_main import verify_token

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
    update_data: FileMetadataUpdate,
    user_token: Any = Depends(verify_token)
):
    
    access_token = user_token["access_token"]

    log_header = {
        "Authorization": f"Bearer {access_token}"
    }

    try:
        motor_collection = MongoMetadata.get_motor_collection()
        
        current_doc = await motor_collection.find_one({"file_name": file_name})
        file_node_id = current_doc["node_id"]
        if not current_doc:
            logger.warning(f"File not found for update: {file_name}")
            raise HTTPException(status_code=404, detail="File not found")

        update_payload_for_set = {}
        
        provided_data = update_data.model_dump(exclude_unset=True, exclude_none=False)

        FIELDS=[k for k in provided_data if k != "additionalAttributes"]
        UPDATED_VALUES=[provided_data[k] for k in FIELDS]
        all_keys = [k for k in provided_data if k != "additionalAttributes"] + list(provided_data.get("additionalAttributes", {}).keys())
        all_values = [provided_data[k] for k in provided_data if k != "additionalAttributes"] + list(provided_data.get("additionalAttributes", {}).values())


        has_updates = False

        for field_name, field_value in provided_data.items():
            if field_name == "additionalAttributes":
                if field_value is None:

                    update_payload_for_set["additionalAttributes"] = None
                    has_updates = True
                elif isinstance(field_value, dict):

                    existing_attrs = current_doc.get("additionalAttributes", {})
                    if isinstance(existing_attrs, dict): # Ensure it's a dict
                        existing_attrs.update(field_value)
                        update_payload_for_set["additionalAttributes"] = existing_attrs
                    else: # existing_attrs is not a dict or doesn't exist, so just set
                        update_payload_for_set["additionalAttributes"] = field_value
                    has_updates = True

                    # REPLACE the entire additionalAttributes field with what's provided:
                    # update_payload_for_set["additionalAttributes"] = field_value
                    # has_updates = True
                # else: field_value for additionalAttributes is not a dict or None, could log/error
            else:
                # This is a standard, top-level field
                update_payload_for_set[field_name] = field_value
                has_updates = True
        
        if not has_updates:
            logger.info(f"No data provided for update on {file_name} or data matches current state.")
            formatted_current_doc = format_db_document_direct(current_doc)
            return formatted_current_doc

        update_payload_for_set["last_updated"] = datetime.now(timezone.utc)

        logger.info(f"Updating document for '{file_name}' with $set: {update_payload_for_set}")
        result = await motor_collection.update_one(
            {"_id": current_doc["_id"]},
            {"$set": update_payload_for_set}
        )
        
        if result.matched_count == 0:
            logger.error(f"Doc {current_doc['_id']} (file: {file_name}) not found during update.")
            raise HTTPException(status_code=404, detail="File disappeared during update process")
        
        if result.modified_count > 0:
            logger.info(f"Successfully updated metadata for '{file_name}'.")
        else:
            logger.info(f"Document for '{file_name}' matched but not modified (data might be same or only timestamp changed if no other data).")
        
        updated_doc_raw = await motor_collection.find_one({"_id": current_doc["_id"]})
        if not updated_doc_raw:
            logger.error(f"Failed to fetch document {current_doc['_id']} after update.")
            raise HTTPException(status_code=500, detail="Failed to retrieve document after update")

        log_data = {
            "action": f"Metadata Field(s): {all_keys}",
            "document_name": file_name,
            "document_id": file_node_id,
            "updates": f"Updated to {all_values}"
        }

        response = requests.get(METADATA_LOGGING_URL, params=log_data, headers=log_header)
        # print(response.status_code)
        
        return format_db_document_direct(updated_doc_raw)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update failed for file '{file_name}': {type(e).__name__} - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"An internal error occurred: {str(e)}")


# @router.put("/api/dms/update-data/{file_name}")
# async def update_file_metadata_by_name(
#     file_name: str,
#     update_data: FileMetadataUpdate,
#     user = Depends(verify_token)
# ):
#     try:
#         db = MONGO_CLIENT["alfresco_files"]
#         collection = db.files
        
#         current_doc = collection.find_one({"file_name": file_name})
#         if not current_doc:
#             raise HTTPException(status_code=404, detail="File not found")

#         update_dict = {"last_updated": datetime.utcnow()}
        
#         for field in STANDARD_FIELDS:
#             if field != "_id" and getattr(update_data, field, None) is not None:
#                 update_dict[field] = getattr(update_data, field)
        
#         if update_data.additionalAttributes:
#             current_additional = {
#                 k: v for k, v in current_doc.items()
#                 if k not in STANDARD_FIELDS and not k.startswith("_")
#             }
            
#             update_dict.update(update_data.additionalAttributes)
        
#         result = collection.update_one(
#             {"file_name": file_name},
#             {"$set": update_dict}
#         )
        
#         updated_doc = collection.find_one({"_id": current_doc["_id"]})
#         return format_metadata_response(updated_doc)

#     except Exception as e:
#         logger.error(f"Update failed: {str(e)}")
#         raise HTTPException(status_code=500, detail=str(e))