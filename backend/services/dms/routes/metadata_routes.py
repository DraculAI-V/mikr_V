from fastapi import APIRouter, HTTPException, Path
import requests
from services.dms.core.dependencies import ALFRESCO_URL, admin_headers, logger

router = APIRouter()

@router.get("/file-metadata/{node_id}", summary="Get metadata for a file by its node ID")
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