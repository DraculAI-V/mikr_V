from fastapi import APIRouter, HTTPException
from pathlib import Path
from fastapi.responses import FileResponse
import webbrowser
from services.dms.core.dependencies import MONGO_CLIENT, fetch_file_from_alfresco, delete_node, logger


router=APIRouter()


@router.get("/get-file/{node_id}")
def get_file(node_id: str):

    try:
        file_path, content_type = fetch_file_from_alfresco(node_id)

        if content_type.startswith("image/") or content_type.startswith("text/") or content_type == "application/pdf":
            webbrowser.open(file_path)

        filename = Path(file_path).name

        headers = {}
        if content_type == "application/pdf":
            headers["Content-Disposition"] = f'inline; filename="{filename}"'

        return FileResponse(file_path, media_type=content_type, filename=filename, headers=headers)

    except HTTPException as e:
        return {"error": str(e.detail)}


@router.delete("/delete/{node_id}")
def delete_file_or_folder(node_id: str):
    try:
        status_code, response_text = delete_node(node_id)
        
        if status_code == 204:
            logger.info(f"Alfresco deletion successful for Node ID '{node_id}'")
            
            try:
                db = MONGO_CLIENT["alfresco_files"]
                collection = db["files"]
                
                result = collection.delete_one({"node_id": node_id})

                if result.deleted_count == 1:
                    logger.info(f"MongoDB entry deleted for Node ID '{node_id}'")
                    return {
                        "message": "File deleted from both Alfresco and MongoDB",
                        "node_id": node_id,
                        "mongo_deletion": "success"
                    }
                else:
                    logger.warning(f"No MongoDB entry found for Node ID '{node_id}'")
                    return {
                        "message": "File deleted from Alfresco but no MongoDB entry found",
                        "node_id": node_id,
                        "mongo_deletion": "not_found"
                    }
                    
            except Exception as mongo_error:
                logger.error(f"Alfresco deletion succeeded but MongoDB failed for {node_id}: {str(mongo_error)}")
                return {
                    "message": "File deleted from Alfresco but MongoDB cleanup failed",
                    "node_id": node_id,
                    "error": str(mongo_error)
                }
                
        else:
            logger.error(f"Alfresco deletion failed for Node ID '{node_id}': {response_text}")
            return {
                "error": "Alfresco deletion failed", 
                "details": response_text,
                "status_code": status_code
            }
            
    except Exception as e:
        logger.error(f"Overall deletion failed for {node_id}: {str(e)}")
        return {
            "error": "Deletion process failed",
            "details": str(e)
        }