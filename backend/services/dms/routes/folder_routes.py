import os
from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel
from datetime import datetime
import magic
import requests
import random
from typing import Optional
from core.dependencies import create_folder_in_alfresco, PARENT_FOLDER_NODE_ID, logger, ALFRESCO_URL, LOGGING_URL, MONGO_CLIENT, upload_file_to_alfresco, extract_file_summary
from verify_main import verify_token

router = APIRouter()


@router.post("/api/dms/create-folder/", summary="Create a folder in alfresco")
# def create_folder(
#     parent_name : str = Query(...,description="The name of the parent folder"),
#     folder_name : str = Query(...,description="The name of the folder to be created")
# ):
def create_folder(
    parent_name : str = Query(...,description="The name of the parent folder"),
    folder_name : str = Query(...,description="The name of the folder to be created"),
    user_token = Depends(verify_token)
):
    access_token = user_token["access_token"]

    log_header = {
            "Authorization": f"Bearer {access_token}"
    }

    db = MONGO_CLIENT["alfresco_files"]
    folders_collection = db["folders"]

    if parent_name=="root":
        parent_id=PARENT_FOLDER_NODE_ID
    
    else:
        folder_record = folders_collection.find_one({"folder_name":parent_name})

        if not folder_record:
            raise HTTPException(
                status_code=404,
                detail=f"Folder with name '{parent_name}' not found in database"
            )
        parent_id=folder_record["node_id"]

    folder_id=create_folder_in_alfresco(parent_id,folder_name)
    if not folder_id:
        logger.error("Failed to ceate folder in Alfesco")
        return {"error": "Failed to create folder structure in Alfresco."}
    
    folder_metadata= {
        "node_id":folder_id,
        "folder_name":folder_name,
        "created_at":datetime.now().isoformat()
    }

    log_data= {
        "user_name":"Admin",
        "action":"Created Folder",
        "document_name":folder_name,
        "document_id":folder_id
    }

    response=requests.get(LOGGING_URL,params=log_data,headers=log_header)
    print(response.status_code)

    folders_collection.insert_one(folder_metadata)

    return {"message":f"Created folder '{folder_name}' with Node ID {folder_id}"}



class FolderCloneRequest(BaseModel):
    folder_path: str

@router.post("/api/dms/clone-folder/", summary="Clone a folder structure and upload its contents into Alfresco")
# def clone_folder(request: FolderCloneRequest, parent_name : str = Query("root",description="The name of the parent folder")):
def clone_folder(request: FolderCloneRequest, parent_name : str = Query("root",description="The name of the parent folder"), user_token = Depends(verify_token)):
    try:
        access_token = user_token["access_token"]

        log_header = {
            "Authorization": f"Bearer {access_token}"
        }

        if os.path.isdir(request.folder_path):
            logger.info(f"Cloning folder structure from '{request.folder_path}' to Alfresco...")

            db = MONGO_CLIENT["alfresco_files"]
            folders_collection = db["folders"]
            files_collection = db["files"]

            if parent_name=="root":
                parent_id=PARENT_FOLDER_NODE_ID
            
            else:
                folder_record = folders_collection.find_one({"folder_name":parent_name})

                if not folder_record:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Folder with name '{parent_name}' not found in database"
                    )
                parent_id=folder_record["node_id"]

            root_folder_name = os.path.basename(request.folder_path)
            root_folder_id = create_folder_in_alfresco(parent_id, root_folder_name)

            if not root_folder_id:
                logger.error("Failed to create root folder in Alfresco.")
                return {"error": "Failed to create folder structure in Alfresco."}

            folder_metadata = {
                "node_id": root_folder_id,
                "folder_name": root_folder_name,
                # "path": request.folder_path,
                "created_at": datetime.now().isoformat()
            }
            folders_collection.insert_one(folder_metadata)

            log_data= {
                    "user_name":"Admin",
                    "action":"Created Folder",
                    "document_name":root_folder_name,
                    "document_id":root_folder_id
                }
            
            response=requests.get(LOGGING_URL,params=log_data, headers=log_header)
            print(response.status_code)

            clone_folder_structure(request.folder_path, root_folder_id, folders_collection, files_collection, access_token)

            
            return {"message": "Folder structure cloned successfully"}
        else:
            logger.error(f"Invalid directory: {request.folder_path}")
            return {"error": "Provided path is not a valid directory"}
    except Exception as e:
        logger.error(f"Error cloning folder: {e}")
        return {"error": str(e)}

def clone_folder_structure(local_path, alfresco_parent_folder_id, folders_collection, files_collection, access_token):
    for item in os.listdir(local_path):
        item_path = os.path.join(local_path, item)
        if os.path.isdir(item_path):
            new_folder_id = create_folder_in_alfresco(alfresco_parent_folder_id, item)
            
            if new_folder_id:
                folder_metadata = {
                    "node_id": new_folder_id,
                    "folder_name": item,
                    "path": item_path,
                    "created_at": datetime.now().isoformat()
                }

                log_data= {
                    "user_name":"Admin",
                    "action":"Created Folder",
                    "document_name":item,
                    "document_id":new_folder_id
                }

                log_header = {
                    "Authorization": f"Bearer {access_token}"
                }

                response=requests.get(LOGGING_URL,params=log_data, headers=log_header)
                print(response.status_code)

                folders_collection.insert_one(folder_metadata)
                
                clone_folder_structure(item_path, new_folder_id, folders_collection, files_collection)
        elif os.path.isfile(item_path):
            mime = magic.Magic(mime=True)
            mime_type = mime.from_file(item_path)
            file_size = os.path.getsize(item_path)
            file_summary = extract_file_summary(item_path, mime_type)
            
            file_node_id = upload_file_to_alfresco(alfresco_parent_folder_id, item_path, item)
            
            if file_node_id:
                # alfresco_path = f"http://localhost/share/proxy/alfresco/slingshot/node/content/workspace/SpacesStore/{file_node_id}/{item}"
                alfresco_path = f"http://proxy:8080/share/proxy/alfresco/slingshot/node/content/workspace/SpacesStore/{file_node_id}/{item}"

                
                file_metadata = {
                    "node_id": file_node_id,
                    "file_name": item,
                    "file_type": os.path.splitext(item)[1][1:].lower(),
                    "file_size": file_size,
                    "category":"N/A",
                    "author": "N/A",
                    "status":random.choice(["trained", "untrained"]),
                    "file_summary": file_summary,
                    "uploaded_at": datetime.now().isoformat(),
                    "alfresco_path": alfresco_path,
                    # "mime_type": mime_type
                }

                log_data= {
                    "user_name":"Admin",
                    "action":"Uploaded File",
                    "document_name":item,
                    "document_id":file_node_id
                }

                log_header = {
                    "Authorization": f"Bearer {access_token}"
                }

                response=requests.get(LOGGING_URL,params=log_data, headers=log_header)
                print(response.status_code)

                files_collection.insert_one(file_metadata)
            else:
                logger.error(f"Failed to upload file '{item}' to Alfresco.")
