from fastapi import APIRouter, HTTPException, Path, Body, Depends
import requests
from pydantic import BaseModel
from core.dependencies import ALFRESCO_URL, admin_headers, logger, MONGO_CLIENT, format_metadata_response
# from verify_main import verify_token

router = APIRouter()

@router.get("/api/dms/all-file-alfresco-metadata/{node_id}", summary="Get metadata for a file by its node ID")
def get_file_metadata(node_id: str = Path(..., description="The node ID of the file")):
# def get_file_metadata(node_id: str = Path(..., description="The node ID of the file"), user = Depends(verify_token)):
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
def get_file_metadata_by_name(file_name: str):
# def get_file_metadata_by_name(file_name: str, user = Depends(verify_token)):
    try:
        db = MONGO_CLIENT["alfresco_files"]
        file_record = db.files.find_one({"file_name": file_name})
        
        if not file_record:
            raise HTTPException(status_code=404, detail="File not found")
        
        return format_metadata_response(file_record)

    except Exception as e:
        logger.error(f"Metadata fetch error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")
    

class DeleteFieldRequest(BaseModel):
    field_name: str
    hard_delete: bool = False  # True = remove completely, False = set to null

@router.delete("/api/dms/delete-metadata-field/{file_name}")
async def delete_metadata_field(
    file_name: str = Path(..., description="Name of the file to update"),
    delete_request: DeleteFieldRequest =Body(...)
):
# async def delete_metadata_field(
#     file_name: str = Path(..., description="Name of the file to update"),
#     delete_request: DeleteFieldRequest =Body(...),
#     user = Depends(verify_token)
# ):
    """
    Delete a specific field from a file's metadata.
    
    Parameters:
    - file_name: Name of the target file
    - field_name: Field to remove (standard or additional)
    - hard_delete: 
        - True: Completely removes the field from document
        - False: Sets field to null (default)
    """
    try:
        db = MONGO_CLIENT["alfresco_files"]
        collection = db["files"]
        
        # Immutable core fields (cannot be deleted, only nullified)
        IMMUTABLE_FIELDS = {"_id", "node_id", "file_name", "uploaded_at"}
        
        # Find the document
        document = collection.find_one({"file_name": file_name})
        if not document:
            raise HTTPException(status_code=404, detail=f"File '{file_name}' not found")
        
        # Validate field exists
        if delete_request.field_name not in document:
            raise HTTPException(
                status_code=404,
                detail=f"Field '{delete_request.field_name}' not found in document"
            )
        
        # Handle protected fields
        if delete_request.field_name in IMMUTABLE_FIELDS and delete_request.hard_delete:
            raise HTTPException(
                status_code=403,
                detail=f"Cannot hard delete protected field: {delete_request.field_name}"
            )
        
        update_operation = {}
        if delete_request.hard_delete:
            update_operation["$unset"] = {delete_request.field_name: ""}
        else:
            update_operation["$set"] = {delete_request.field_name: None}
        
        result = collection.update_one(
            {"file_name": file_name},
            update_operation
        )
        
        if result.modified_count == 0:
            raise HTTPException(
                status_code=500,
                detail="No changes made - update operation failed"
            )
        
        updated_doc = collection.find_one({"file_name": file_name})
        return {
            "message": "Field deleted successfully",
            "deleted_field": delete_request.field_name,
            "hard_delete": delete_request.hard_delete,
            "updated_document": format_metadata_response(updated_doc)
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error deleting field '{delete_request.field_name}' from '{file_name}': {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Field deletion failed: {str(e)}"
        )