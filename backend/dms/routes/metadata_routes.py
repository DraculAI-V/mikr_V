from fastapi import APIRouter, HTTPException, Path, Body, Depends
import requests
from pydantic import BaseModel
from core.model.models import MongoMetadata
from beanie import Document
from datetime import datetime, timezone
from typing import Optional, Any, Dict
import asyncio
from core.dependencies import ALFRESCO_URL, admin_headers, logger, METADATA_LOGGING_URL, format_db_document_direct
from verify_main import verify_token

router = APIRouter()

@router.get("/api/dms/all-file-alfresco-metadata/{node_id}", summary="Get metadata for a file by its node ID")
def get_file_metadata(node_id: str = Path(..., description="The node ID of the file"), user = Depends(verify_token)):
    try:
        metadata_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_id}"
        response = requests.get(metadata_url, headers=admin_headers)
        
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=f"Error fetching metadata: {response.text}")

        metadata = response.json()

        formatted_metadata = {
            "entry": {
                "id": metadata["entry"].get("id"),
                "name": metadata["entry"].get("name"),
                "nodeType": metadata["entry"].get("nodeType"),
                "parentId": metadata["entry"].get("parentId"),
                "isFile": metadata["entry"].get("isFile", False),
                "isFolder": metadata["entry"].get("isFolder", False),
                "createdAt": metadata["entry"].get("createdAt"),
                "createdByUser": {
                    "id": metadata["entry"].get("createdByUser", {}).get("id"),
                    "displayName": metadata["entry"].get("createdByUser", {}).get("displayName")
                },
                "modifiedAt": metadata["entry"].get("modifiedAt"),
                "modifiedByUser": {
                    "id": metadata["entry"].get("modifiedByUser", {}).get("id"),
                    "displayName": metadata["entry"].get("modifiedByUser", {}).get("displayName")
                },
                "content": {
                    "mimeType": metadata["entry"].get("content", {}).get("mimeType"),
                    "mimeTypeName": metadata["entry"].get("content", {}).get("mimeTypeName"),
                    "sizeInBytes": metadata["entry"].get("content", {}).get("sizeInBytes"),
                    "encoding": metadata["entry"].get("content", {}).get("encoding")
                },
                "allowableOperations": metadata["entry"].get("allowableOperations", []),
                "path": {
                    "name": metadata["entry"].get("path", {}).get("name"),
                    "id": metadata["entry"].get("path", {}).get("elements", [{}])[-1].get("id"),
                    "isComplete": True
                },
                "aspectNames": metadata["entry"].get("aspectNames", []),
                "properties": metadata["entry"].get("properties", {}),
                "permissions": {
                    "isInheritanceEnabled": metadata["entry"].get("permissions", {}).get("isInheritanceEnabled", False),
                    "inherited": metadata["entry"].get("permissions", {}).get("inherited", []),
                    "locallySet": metadata["entry"].get("permissions", {}).get("locallySet", [])
                },
                "versionLabel": metadata["entry"].get("versionLabel"),
                "versionComment": metadata["entry"].get("versionComment"),
                "contentUrl": f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_id}/content"
            }
        }

        return formatted_metadata

    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching metadata for node ID '{node_id}': {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch metadata from Alfresco")
    
@router.get("/api/dms/file-metadata/{file_name}")
async def get_file_metadata_by_name(file_name: str, user = Depends(verify_token)):
    try:
        motor_collection = MongoMetadata.get_motor_collection()
        
        raw_file_record = await motor_collection.find_one({"file_name": file_name})
        
        if not raw_file_record:
            logger.warning(f"File metadata not found for file_name: {file_name}")
            raise HTTPException(status_code=404, detail="File not found")
        
        logger.info(f"Raw file record fetched for {file_name}: {raw_file_record}")

        formatted_response = format_db_document_direct(raw_file_record)
        
        return formatted_response

    except HTTPException: # Re-raise HTTPExceptions directly
        raise
    except Exception as e:
        logger.error(f"Error fetching metadata for '{file_name}': {type(e).__name__} - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error while fetching metadata")


# @router.get("/api/dms/file-metadata/{file_name}")
# async def get_file_metadata_by_name(file_name: str, user = Depends(verify_token)):
#     try:
#         # db = MONGO_CLIENT["alfresco_files"]
#         # file_record = db.files.find_one({"file_name": file_name})
#         file_record = await MongoMetadata.find_one(MongoMetadata.file_name == file_name)
        
#         if not file_record:
#             raise HTTPException(status_code=404, detail="File not found")
        
#         return format_metadata_response(file_record.model_dump(by_alias=True, exclude_none=True))

#     except Exception as e:
#         logger.error(f"Metadata fetch error: {str(e)}")
#         raise HTTPException(status_code=500, detail="Internal server error")
    


class DeleteFieldRequest(BaseModel):
    field_name: str
    hard_delete: bool = False  # True = remove completely, False = set to null

@router.delete("/api/dms/delete-metadata-field/{file_name}")
async def delete_metadata_field(
    file_name: str = Path(..., description="Name of the file to update"),
    delete_request: DeleteFieldRequest = Body(...),
    user_token=Depends(verify_token)
):
    access_token = user_token["access_token"]

    log_header = {
        "Authorization": f"Bearer {access_token}"
    }

    logger.info(f"Attempting to delete field '{delete_request.field_name}' from file '{file_name}', hard_delete={delete_request.hard_delete}")

    try:
        IMMUTABLE_FIELDS = {"_id", "node_id", "file_name", "uploaded_at", "alfresco_path"}
        FIELD_TO_DELETE = delete_request.field_name

        if FIELD_TO_DELETE == "additionalAttributes":
            logger.warning(f"Attempt to delete the entire 'additionalAttributes' object for '{file_name}', which is not permitted.")
            raise HTTPException(
                status_code=403,
                detail="Deleting the entire 'additionalAttributes' object is not permitted. Delete individual keys within it instead."
            )

        motor_collection = MongoMetadata.get_motor_collection()
        current_doc_raw = await motor_collection.find_one({"file_name": file_name})

        if not current_doc_raw:
            logger.warning(f"File '{file_name}' not found in database for field deletion.")
            raise HTTPException(status_code=404, detail=f"File '{file_name}' not found")
        
        document_id = current_doc_raw["_id"]
        file_node_id = current_doc_raw["node_id"]

        known_model_fields = set(MongoMetadata.model_fields.keys())
        target_db_path: Optional[str] = None

        if FIELD_TO_DELETE in IMMUTABLE_FIELDS:
            logger.warning(f"Attempt to modify/delete immutable top-level field '{FIELD_TO_DELETE}' on '{file_name}'.")
            raise HTTPException(
                status_code=403,
                detail=f"Cannot modify or delete protected field: {FIELD_TO_DELETE}"
            )

        if FIELD_TO_DELETE in known_model_fields:
            if FIELD_TO_DELETE != "additionalAttributes":
                target_db_path = FIELD_TO_DELETE
                logger.info(f"Targeting top-level model field '{target_db_path}' for file '{file_name}'.")
        else:
            doc_additional_attributes = current_doc_raw.get("additionalAttributes")
            if isinstance(doc_additional_attributes, dict) and FIELD_TO_DELETE in doc_additional_attributes:
                target_db_path = f"additionalAttributes.{FIELD_TO_DELETE}"
                logger.info(
                    f"Targeting field '{FIELD_TO_DELETE}' within 'additionalAttributes' for file '{file_name}'. Path: '{target_db_path}'."
                )

        if target_db_path is None:
            logger.warning(
                f"Field '{FIELD_TO_DELETE}' not found as a deletable top-level field or within 'additionalAttributes' for file '{file_name}'."
            )
            raise HTTPException(
                status_code=404,
                detail=f"Field '{FIELD_TO_DELETE}' not found for deletion in the document '{file_name}'."
            )
        
        update_operation: Dict[str, Any] = {}
        if delete_request.hard_delete:
            update_operation["$unset"] = {target_db_path: ""}
        else:
            update_operation["$set"] = {target_db_path: None}
        
        if "$set" not in update_operation:
            update_operation["$set"] = {}
        update_operation["$set"]["last_updated"] = datetime.now(timezone.utc)

        logger.info(f"Performing MongoDB update on document ID {document_id} (file: {file_name}) with operation: {update_operation}")
        
        db_update_result = await motor_collection.update_one(
            {"_id": document_id},
            update_operation
        )

        if db_update_result.matched_count == 0:
            logger.error(f"Document with ID {document_id} (file_name: '{file_name}') not found during MongoDB update_one operation (possible race condition).")
            raise HTTPException(status_code=404, detail="Document not found during the update operation (it may have been deleted concurrently).")
        
        if db_update_result.modified_count == 0:
            logger.info(f"Document ID {document_id} (file: {file_name}) matched but was not modified by the update. "
                        f"This can happen if the field was already in the target state (e.g., null for soft delete, or absent for hard delete).")
        else:
            logger.info(f"MongoDB update_one successful for document ID {document_id} (file: {file_name}). Modified count: {db_update_result.modified_count}")

        raw_doc_after_update = await motor_collection.find_one({"_id": document_id})
        if not raw_doc_after_update:
            logger.error(f"CRITICAL: Document with ID {document_id} (file_name: '{file_name}') could not be fetched from MongoDB after update!")
            raise HTTPException(status_code=500, detail="Failed to fetch document after update for response generation.")

        final_response_document = format_db_document_direct(raw_doc_after_update)

        log_data = {
            "action": f"Metadata Field: {FIELD_TO_DELETE}",
            "document_name": file_name,
            "document_id": file_node_id,
            "updates": "hard_deleted" if delete_request.hard_delete else "soft_deleted (set to null)"
        }

        response = requests.get(METADATA_LOGGING_URL, params=log_data, headers=log_header)
        # print(response.status_code)
        
        logger.info(f"Successfully processed delete request for field '{FIELD_TO_DELETE}' from file '{file_name}'.")
        return {
            "message": "Field operation completed successfully",
            "field_name_requested": FIELD_TO_DELETE,
            "hard_delete": delete_request.hard_delete,
            # "actual_db_path_targeted": target_db_path,
            "updated_document": final_response_document
        }

    except HTTPException as http_exc:
        raise
    except Exception as e:
        logger.error(f"Unexpected error deleting field '{delete_request.field_name}' from file '{file_name}': {type(e).__name__} - {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred during field deletion: {str(e)}")




















    # logger.info(f"Attempting to delete field '{delete_request.field_name}' from '{file_name}', hard_delete={delete_request.hard_delete}")

    # try:
    #     IMMUTABLE_FIELDS = {"_id", "node_id", "file_name", "uploaded_at", "alfresco_path"}

    #     document_check = await MongoMetadata.find_one(MongoMetadata.file_name == file_name)
    #     if not document_check:
    #         logger.warning(f"File '{file_name}' not found in database for initial check.")
    #         raise HTTPException(status_code=404, detail=f"File '{file_name}' not found")
        
    #     document_id = document_check.id

    #     known_model_fields = set(MongoMetadata.model_fields.keys())
    #     if delete_request.field_name not in known_model_fields:
    #         logger.warning(
    #             f"Field '{delete_request.field_name}' is not a defined field in the MongoMetadata model for '{file_name}'. "
    #             f"Operation will proceed; MongoDB will handle if field doesn't exist in the document."
    #         )

    #     if delete_request.field_name in IMMUTABLE_FIELDS:
    #         logger.warning(f"Attempt to modify/delete immutable field '{delete_request.field_name}' on '{file_name}'.")
    #         raise HTTPException(
    #             status_code=403,
    #             detail=f"Cannot modify or delete protected field: {delete_request.field_name}"
    #         )

    #     update_operation = {}
    #     if delete_request.hard_delete:
    #         update_operation["$unset"] = {delete_request.field_name: ""}
    #         if delete_request.field_name == "file_size" and \
    #            not ("Optional" in str(MongoMetadata.model_fields["file_size"].annotation) or \
    #                 type(None) in getattr(MongoMetadata.model_fields["file_size"].annotation, '__args__', [])):
    #             logger.warning(f"Hard deleting 'file_size' which is non-optional in the model. This document may become invalid for future Pydantic model loading if not repopulated.")
    #     else: 
    #         update_operation["$set"] = {delete_request.field_name: None}

    #     logger.info(f"Performing MongoDB update on document ID {document_id} with operation: {update_operation}")
        
    #     motor_collection = MongoMetadata.get_motor_collection()
    #     db_update_result = await motor_collection.update_one(
    #         {"_id": document_id},
    #         update_operation
    #     )

    #     if db_update_result.matched_count == 0:
    #         logger.error(f"Document with ID {document_id} (file_name: '{file_name}') not found during MongoDB update_one operation!")
    #         raise HTTPException(status_code=404, detail="Document not found during the update operation.")
        
    #     if db_update_result.modified_count == 0 and db_update_result.matched_count > 0:
    #         logger.info(f"Document ID {document_id} matched but was not modified by update. Expected if field was already in target state.")
    #     else:
    #         logger.info(f"MongoDB update_one successful for document ID {document_id}. Modified count: {db_update_result.modified_count}")

    #     raw_doc_after_update = await motor_collection.find_one({"_id": document_id})

    #     if not raw_doc_after_update:
    #         logger.error(f"CRITICAL: Document with ID {document_id} (file_name: '{file_name}') could not be fetched from MongoDB after update!")
    #         raise HTTPException(status_code=500, detail="Failed to fetch document after update for response generation.")

    #     final_response_document = format_db_document_direct(raw_doc_after_update)
        
    #     logger.info(f"Successfully processed delete request for field '{delete_request.field_name}' from '{file_name}'.")
    #     return {
    #         "message": "Field deleted successfully",
    #         "deleted_field": delete_request.field_name,
    #         "hard_delete": delete_request.hard_delete,
    #         "updated_document": final_response_document
    #     }

    # except HTTPException as http_exc:
    #     logger.error(f"HTTPException for '{file_name}', field '{delete_request.field_name}': {http_exc.status_code} - {http_exc.detail}")
    #     raise
    # except Exception as e:
    #     logger.error(f"Unexpected error deleting field '{delete_request.field_name}' from '{file_name}': {type(e).__name__} - {str(e)}", exc_info=True)
    #     raise HTTPException(status_code=500, detail=f"An unexpected error occurred during field deletion: {str(e)}")




















# @router.delete("/api/dms/delete-metadata-field/{file_name}")
# async def delete_metadata_field(
#     file_name: str = Path(..., description="Name of the file to update"),
#     delete_request: DeleteFieldRequest = Body(...),
#     user=Depends(verify_token)
# ):
#     logger.info(f"Attempting to delete field '{delete_request.field_name}' from '{file_name}', hard_delete={delete_request.hard_delete}")

#     try:
#         IMMUTABLE_FIELDS = {"_id", "node_id", "file_name", "uploaded_at", "alfresco_path"}

#         # 1. Fetch initial document
#         logger.info(f"Fetching initial document for file_name='{file_name}'")
#         document = await MongoMetadata.find_one(MongoMetadata.file_name == file_name)
#         if not document:
#             logger.warning(f"File '{file_name}' not found in database.")
#             raise HTTPException(status_code=404, detail=f"File '{file_name}' not found")

#         logger.info(f"Initial document state (from Beanie model_dump()): {document.model_dump(exclude_none=False)}") # Log all fields
#         # Specifically log file_size
#         initial_file_size = getattr(document, 'file_size', 'FIELD_NOT_PRESENT_OR_ERROR')
#         logger.info(f"Initial document: _id={document.id}, file_name='{document.file_name}', file_size={initial_file_size} (type: {type(initial_file_size)})")

#         defined_fields = set(document.model_fields.keys())
#         if hasattr(document, 'model_extra') and document.model_extra:
#             defined_fields.update(document.model_extra.keys())

#         if delete_request.field_name not in defined_fields:
#             doc_dict_check = document.model_dump()
#             if delete_request.field_name not in doc_dict_check:
#                 logger.warning(f"Field '{delete_request.field_name}' not found in document model or its current data for '{file_name}'. Defined fields: {defined_fields}, Doc keys: {list(doc_dict_check.keys())}")
#                 raise HTTPException(
#                     status_code=404,
#                     detail=f"Field '{delete_request.field_name}' not found in document."
#                 )

#         if delete_request.field_name in IMMUTABLE_FIELDS:
#             logger.warning(f"Attempt to modify immutable field '{delete_request.field_name}' on '{file_name}'.")
#             raise HTTPException(
#                 status_code=403,
#                 detail=f"Cannot modify protected field: {delete_request.field_name}"
#             )

#         update_operation = {}
#         if delete_request.hard_delete:
#             update_operation["$unset"] = {delete_request.field_name: ""}
#         else:
#             update_operation["$set"] = {delete_request.field_name: None}

#         logger.info(f"Performing update on document ID {document.id} with operation: {update_operation}")
#         await document.update(update_operation)
#         logger.info(f"Update operation supposedly completed for document ID {document.id}.")

#         logger.info(f"PAUSE AND CHECK DB: Document ID '{document.id}' (file_name: '{file_name}') should now be updated in MongoDB. "
#                     f"Please query collection '{MongoMetadata.Settings.name}' for this document and inspect its 'file_size' field and the field '{delete_request.field_name}'.")
#         logger.info(f"Attempting to fetch updated document with Beanie using ID: {document.id}")
#         updated_doc = await MongoMetadata.get(document.id) # Pydantic validation happens here

#         if not updated_doc:
#             # This would be very unusual if the update "succeeded" and the doc existed before
#             logger.error(f"Beanie's MongoMetadata.get({document.id}) returned None after update. "
#                          f"This means either the document was truly deleted or it's failing validation so severely "
#                          f"that Beanie cannot construct an object. Check the DB manually for _id: {document.id}")
#             raise HTTPException(status_code=404, detail="Document not found via Beanie after update.")

#         logger.info(f"Successfully fetched updated_doc with Beanie. file_size={updated_doc.file_size}")
#         logger.info(f"Updated document state (from Beanie model_dump()): {updated_doc.model_dump(exclude_none=False)}")


#         # 4. Format response
#         formatted_doc = format_metadata_response(updated_doc)

#         if delete_request.hard_delete:
#             if delete_request.field_name in formatted_doc:
#                 del formatted_doc[delete_request.field_name]
#             if "additionalAttributes" in formatted_doc and \
#                delete_request.field_name in formatted_doc["additionalAttributes"]:
#                 del formatted_doc["additionalAttributes"][delete_request.field_name]
#                 if not formatted_doc["additionalAttributes"]:
#                     del formatted_doc["additionalAttributes"]
        
#         logger.info(f"Successfully deleted field '{delete_request.field_name}' from '{file_name}'.")
#         return {
#             "message": "Field deleted successfully",
#             "deleted_field": delete_request.field_name,
#             "hard_delete": delete_request.hard_delete,
#             "updated_document": formatted_doc
#         }

#     except HTTPException as http_exc:
#         logger.error(f"HTTPException caught: {http_exc.status_code} - {http_exc.detail}", exc_info=False) # Log less verbose for HTTPExceptions
#         raise
#     except Exception as e:
#         logger.error(f"UNEXPECTED EXCEPTION while deleting field '{delete_request.field_name}' from '{file_name}': {type(e).__name__} - {str(e)}", exc_info=True)
#         raise HTTPException(status_code=500, detail=f"Field deletion failed due to an internal error: {str(e)}")


# class DeleteFieldRequest(BaseModel):
#     field_name: str
#     hard_delete: bool = False  # True = remove completely, False = set to null

# @router.delete("/api/dms/delete-metadata-field/{file_name}")
# async def delete_metadata_field(
#     file_name: str = Path(..., description="Name of the file to update"),
#     delete_request: DeleteFieldRequest =Body(...),
#     user = Depends(verify_token)
# ):
#     """
#     Delete a specific field from a file's metadata.
    
#     Parameters:
#     - file_name: Name of the target file
#     - field_name: Field to remove (standard or additional)
#     - hard_delete: 
#         - True: Completely removes the field from document
#         - False: Sets field to null (default)
#     """
#     try:
#         db = MONGO_CLIENT["alfresco_files"]
#         collection = db["files"]
        
#         # Immutable core fields (cannot be deleted, only nullified)
#         IMMUTABLE_FIELDS = {"_id", "node_id", "file_name", "uploaded_at"}
        
#         # Find the document
#         # document = collection.find_one({"file_name": file_name})
#         document = await MongoMetadata.find_one(MongoMetadata.file_name == file_name)
#         if not document:
#             raise HTTPException(status_code=404, detail=f"File '{file_name}' not found")
        
#         # Validate field exists
#         # if delete_request.field_name not in document:
#         if delete_request.field_name not in document.dict():
#             raise HTTPException(
#                 status_code=404,
#                 detail=f"Field '{delete_request.field_name}' not found in document"
#             )
        
#         # Handle protected fields
#         if delete_request.field_name in IMMUTABLE_FIELDS and delete_request.hard_delete:
#             raise HTTPException(
#                 status_code=403,
#                 detail=f"Cannot hard delete protected field: {delete_request.field_name}"
#             )
        
#         update_operation = {}
#         if delete_request.hard_delete:
#             # update_operation["$unset"] = {delete_request.field_name: ""}
#              await document.update({"$unset": {delete_request.field_name: ""}})
#         else:
#             # update_operation["$set"] = {delete_request.field_name: None}
#             setattr(document, delete_request.field_name, None)
#             await document.save()
        
#         modified_count = await MongoMetadata.find_one(MongoMetadata.file_name == file_name).update(update_operation)
        
#         if modified_count == 0:
#             raise HTTPException(
#                 status_code=500,
#                 detail="No changes made - update operation failed"
#             )
        
#         updated_doc = await MongoMetadata.find_one(MongoMetadata.file_name == file_name)
#         return {
#             "message": "Field deleted successfully",
#             "deleted_field": delete_request.field_name,
#             "hard_delete": delete_request.hard_delete,
#             "updated_document": format_metadata_response(updated_doc)
#         }
        
#     except HTTPException as e:
#         raise e
#     except Exception as e:
#         logger.error(f"Error deleting field '{delete_request.field_name}' from '{file_name}': {str(e)}")
#         raise HTTPException(
#             status_code=500,
#             detail=f"Field deletion failed: {str(e)}"
#         )