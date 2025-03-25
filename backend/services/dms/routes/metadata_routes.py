from fastapi import APIRouter, HTTPException, Path
import requests
from services.dms.core.dependencies import ALFRESCO_URL, admin_headers, logger, MONGO_CLIENT

router = APIRouter()

@router.get("/all-file-alfresco-metadata/{node_id}", summary="Get metadata for a file by its node ID")
def get_file_metadata(node_id: str = Path(..., description="The node ID of the file")):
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
    

@router.get("/file-metadata/{file_name}", summary="Get all metadata for a file by its name from MongoDB")
def get_file_metadata_by_name(file_name: str = Path(..., description="The name of the file to fetch metadata for")):
    try:
        db = MONGO_CLIENT["alfresco_files"]
        collection = db["files"]
        
        file_metadata = collection.find_one({"file_name": file_name})
        
        if not file_metadata:
            raise HTTPException(
                status_code=404,
                detail=f"File with name '{file_name}' not found in database"
            )
        
        # Convert ObjectId to string and remove MongoDB's _id field
        if "_id" in file_metadata:
            file_metadata["id"] = str(file_metadata["_id"])
            del file_metadata["_id"]
        
        # Also get the Alfresco metadata for completeness
        if "node_id" in file_metadata:
            alfresco_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{file_metadata['node_id']}"
            alfresco_response = requests.get(alfresco_url, headers=admin_headers)
            
            if alfresco_response.status_code == 200:
                file_metadata["alfresco_metadata"] = alfresco_response.json().get("entry", {})
        
        return file_metadata

    except HTTPException as e:
        raise e
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching Alfresco metadata for file '{file_name}': {e}")
        # Return just the MongoDB data if Alfresco fetch fails
        return file_metadata
    except Exception as e:
        logger.error(f"Error fetching metadata for file '{file_name}': {e}")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while fetching metadata: {str(e)}"
        )