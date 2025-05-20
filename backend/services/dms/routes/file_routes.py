from fastapi import APIRouter, HTTPException, Depends
from pathlib import Path
from fastapi.responses import FileResponse
from pydantic import BaseModel
import requests
import webbrowser
from core.model.models import MongoMetadata,FolderMetadata
from core.dependencies import MONGO_CLIENT, ALFRESCO_URL, fetch_file_from_alfresco, delete_node, admin_headers, logger, LOGGING_URL
from verify_main import verify_token


router=APIRouter()


@router.get("/api/dms/get-file/{node_id}")
def get_file(node_id: str,user = Depends(verify_token)):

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


@router.get("/api/dms/get-file-by-name/{file_name}")
async def get_file_by_name(file_name: str):
# async def get_file_by_name(file_name: str, user = Depends(verify_token)):

    try:
        # db = MONGO_CLIENT["alfresco_files"]
        # file_record = db.files.find_one(
        #     {"file_name": file_name},
        #     sort=[("uploaded_at", -1)]  # Get most recent if duplicates exist
        # )
        file_record = await MongoMetadata.find(
            MongoMetadata.file_name == file_name
        ).sort("-uploaded_at").first_or_none()


        if not file_record:
            raise HTTPException(
                status_code=404,
                detail=f"File '{file_name}' not found in database"
            )

        node_id = file_record.node_id

        file_path, content_type = fetch_file_from_alfresco(node_id)
        
        if content_type.startswith("image/") or content_type.startswith("text/") or content_type == "application/pdf":
            webbrowser.open(file_path)

        filename = Path(file_path).name

        headers = {}
        if content_type == "application/pdf":
            headers["Content-Disposition"] = f'inline; filename="{filename}"'

        return FileResponse(file_path, media_type=content_type, filename=filename, headers=headers)

        # if content_type.startswith(("image/", "text/")) or content_type == "application/pdf":
        #     webbrowser.open(file_path)

        # return FileResponse(
        #     file_path,
        #     media_type=content_type,
        #     filename=file_name,
        #     headers={
        #         "Content-Disposition": f'inline; filename="{file_name}"'
        #     }
        # )

    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error retrieving file '{file_name}': {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.delete("/api/dms/delete/{node_id}")
async def delete_file_or_folder(node_id: str, user_token = Depends(verify_token)):
# def delete_file_or_folder(node_id: str):
    try:
        user_data = user_token["user"]
        access_token = user_token["access_token"]

        log_header = {
            "Authorization": f"Bearer {access_token}"
        }


        status_code, response_text = delete_node(node_id)
        
        if status_code == 204:
            logger.info(f"Alfresco deletion successful for Node ID '{node_id}'")
            
            try:
                # db = MONGO_CLIENT["alfresco_files"]
                # file_collection = db["files"]
                # folder_collection = db["folders"]
                
                # folder_data = folder_collection.find_one({"node_id": node_id})
                folder_data = await FolderMetadata.find_one(FolderMetadata.node_id == node_id)
                
                if folder_data:
                    # result = folder_collection.delete_one({"node_id": node_id})
                    delete_result = await folder_data.delete()

                    if delete_result.deleted_count == 1:
                        logger.info(f"Folder deleted from MongoDB for Node ID '{node_id}'")

                        log_data= {
                            "user_name":"Admin",
                            "action":"Deleted Folder",
                            "document_name":folder_data.folder_name,
                            "document_id":node_id
                        }

                        response=requests.get(LOGGING_URL,params=log_data,headers=log_header)
                        print(f"Logging response status: {response.status_code}")

                        return {
                            "message": "Folder deleted from both Alfresco and MongoDB",
                            "node_id": node_id,
                            "mongo_deletion": "success"
                        }
                    else:
                        logger.warning(f"Failed to delete folder from MongoDB for Node ID '{node_id}'")
                        return {
                            "message": "Folder deleted from Alfresco but MongoDB folder entry not found",
                            "node_id": node_id,
                            "mongo_deletion": "not_found"
                        }
                
                else:
                    # file_data = file_collection.find_one({"node_id": node_id})
                    # result = file_collection.delete_one({"node_id": node_id})
                    file_data = await MongoMetadata.find_one(MongoMetadata.node_id == node_id)
                    file_name = file_data.file_name
                    delete_result = await file_data.delete()


                    if delete_result.deleted_count == 1:
                        logger.info(f"File deleted from MongoDB for Node ID '{node_id}'")
                        # file_name = file_data.get("file_name", "File name not found")
                        log_data = {
                            "user_name": "Admin",
                            "action": "Deleted File",
                            "document_name": file_name,
                            "document_id": node_id
                        }

                        response = requests.get(LOGGING_URL, params=log_data,headers=log_header)
                        logger.info(f"Logging response status: {response.status_code}")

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
                    "message": "File/folder deleted from Alfresco but MongoDB cleanup failed",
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
    

@router.delete("/api/dms/delete-by-name/{file_name}")
async def delete_file_by_name(file_name: str, user_token = Depends(verify_token)):
# def delete_file_by_name(file_name: str):
    try:
        user_data = user_token["user"]
        access_token = user_token["access_token"]

        log_header = {
            "Authorization": f"Bearer {access_token}"
        }

        # db = MONGO_CLIENT["alfresco_files"]
        # collection = db["files"]
        
        # file_record = collection.find_one({"file_name": file_name})
        file_record = await MongoMetadata.find_one(MongoMetadata.file_name == file_name)
        
        if not file_record:
            raise HTTPException(
                status_code=404,
                detail=f"File with name '{file_name}' not found in database"
            )
        
        node_id = file_record.node_id
        
        delete_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_id}"
        response = requests.delete(delete_url, headers=admin_headers)
        
        if response.status_code != 204:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Failed to delete file from Alfresco: {response.text}"
            )
        
        # delete_result = collection.delete_one({"node_id": node_id})
        delete_result=await file_record.delete()
        
        if delete_result.deleted_count == 0:
            logger.warning(f"File deleted from Alfresco but MongoDB entry not found for node_id: {node_id}")
            return {
                "message": "File deleted from Alfresco but MongoDB entry not found",
                "file_name": file_name,
                "node_id": node_id
            }
        
        logger.info(f"Successfully deleted file '{file_name}' (node_id: {node_id}) from both Alfresco and MongoDB")

        log_data = {
            "user_name": "Admin",
            "action": "Deleted File",
            "document_name": file_name,
            "document_id": node_id
        }
        response = requests.get(LOGGING_URL, params=log_data, headers=log_header)
        logger.info(f"Logging response status: {response.status_code}")
        return {
            "message": "File deleted successfully from both Alfresco and MongoDB",
            "file_name": file_name,
            "node_id": node_id
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error deleting file by name '{file_name}': {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while deleting file: {str(e)}"
        )