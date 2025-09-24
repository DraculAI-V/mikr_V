import os
from fastapi import APIRouter, HTTPException, Query, Depends, UploadFile, File
from pydantic import BaseModel
from datetime import datetime
import shutil
import zipfile
import tempfile
import magic
import requests
import random
from typing import Optional
from core.model.models import FolderMetadata, MongoMetadata
from core.dependencies import create_folder_in_alfresco, PARENT_FOLDER_NODE_ID, logger, ALFRESCO_URL, LOGGING_URL, MONGO_CLIENT, upload_file_to_alfresco, extract_file_summary
from verify_main import verify_token

router = APIRouter()

@router.post("/api/dms/create-folder/", summary="Create a folder in Alfresco")
async def create_folder(
    parent_name: str = Query(..., description="The name of the parent folder"),
    folder_name: str = Query(..., description="The name of the folder to be created"),
    user_token = Depends(verify_token)
):
    access_token = user_token["access_token"]

    log_header = {
        "Authorization": f"Bearer {access_token}"
    }

    if parent_name == "root":
        parent_id = PARENT_FOLDER_NODE_ID
    else:
        folder_record = await FolderMetadata.find_one(FolderMetadata.folder_name == parent_name)
        if not folder_record:
            raise HTTPException(
                status_code=404,
                detail=f"Folder with name '{parent_name}' not found in database"
            )
        parent_id = folder_record.node_id

    folder_id = create_folder_in_alfresco(parent_id, folder_name)
    if not folder_id:
        logger.error("Failed to create folder in Alfresco")
        return {"error": "Failed to create folder structure in Alfresco."}

    folder_doc = FolderMetadata(
        node_id=folder_id,
        folder_name=folder_name,
        created_at=datetime.now().isoformat()
    )
    await folder_doc.insert()

    log_data = {
        "user_name": "Admin",
        "action": "Created Folder",
        "document_name": folder_name,
        "document_id": folder_id
    }

    response = requests.get(LOGGING_URL, params=log_data, headers=log_header)
    # print(response.status_code)

    return {"message": f"Created folder '{folder_name}' with Node ID {folder_id}"}


# @router.post("/api/dms/create-folder/", summary="Create a folder in alfresco")
# # def create_folder(
# #     parent_name : str = Query(...,description="The name of the parent folder"),
# #     folder_name : str = Query(...,description="The name of the folder to be created")
# # ):
# def create_folder(
#     parent_name : str = Query(...,description="The name of the parent folder"),
#     folder_name : str = Query(...,description="The name of the folder to be created"),
#     user_token = Depends(verify_token)
# ):
#     access_token = user_token["access_token"]

#     log_header = {
#             "Authorization": f"Bearer {access_token}"
#     }

#     db = MONGO_CLIENT["alfresco_files"]
#     folders_collection = db["folders"]

#     if parent_name=="root":
#         parent_id=PARENT_FOLDER_NODE_ID
    
#     else:
#         folder_record = folders_collection.find_one({"folder_name":parent_name})

#         if not folder_record:
#             raise HTTPException(
#                 status_code=404,
#                 detail=f"Folder with name '{parent_name}' not found in database"
#             )
#         parent_id=folder_record["node_id"]

#     folder_id=create_folder_in_alfresco(parent_id,folder_name)
#     if not folder_id:
#         logger.error("Failed to ceate folder in Alfesco")
#         return {"error": "Failed to create folder structure in Alfresco."}
    
#     folder_metadata= {
#         "node_id":folder_id,
#         "folder_name":folder_name,
#         "created_at":datetime.now().isoformat()
#     }

#     log_data= {
#         "user_name":"Admin",
#         "action":"Created Folder",
#         "document_name":folder_name,
#         "document_id":folder_id
#     }

#     response=requests.get(LOGGING_URL,params=log_data,headers=log_header)
#     print(response.status_code)

#     folders_collection.insert_one(folder_metadata)

#     return {"message":f"Created folder '{folder_name}' with Node ID {folder_id}"}



class FolderCloneRequest(BaseModel):
    folder_path: str

@router.post("/api/dms/clone-folder/", summary="Clone a folder structure and upload its contents into Alfresco")
async def clone_folder(request: FolderCloneRequest, parent_name : str = Query("root",description="The name of the parent folder"), user_token = Depends(verify_token)):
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
                folder_record = await FolderMetadata.find_one(FolderMetadata.folder_name == parent_name)
                # folder_record = folders_collection.find_one({"folder_name":parent_name})

                if not folder_record:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Folder with name '{parent_name}' not found in database"
                    )
                parent_id=folder_record.node_id

            root_folder_name = os.path.basename(request.folder_path)
            root_folder_id = create_folder_in_alfresco(parent_id, root_folder_name)

            if not root_folder_id:
                logger.error("Failed to create root folder in Alfresco.")
                return {"error": "Failed to create folder structure in Alfresco."}

            folder_doc = FolderMetadata(
                node_id=root_folder_id,
                folder_name=root_folder_name,
                created_at=datetime.now().isoformat()
            )
            await folder_doc.insert()

            # folder_metadata = {
            #     "node_id": root_folder_id,
            #     "folder_name": root_folder_name,
            #     # "path": request.folder_path,
            #     "created_at": datetime.now().isoformat()
            # }
            # folders_collection.insert_one(folder_metadata)

            log_data= {
                    "user_name":"Admin",
                    "action":"Created Folder",
                    "document_name":root_folder_name,
                    "document_id":root_folder_id
                }
            
            response=requests.get(LOGGING_URL,params=log_data, headers=log_header)
            # print(response.status_code)

            # clone_folder_structure(request.folder_path, root_folder_id, folders_collection, files_collection, access_token)
            await clone_folder_structure(request.folder_path, root_folder_id, access_token)

            
            return {"message": "Folder structure cloned successfully"}
        else:
            logger.error(f"Invalid directory: {request.folder_path}")
            return {"error": "Provided path is not a valid directory"}
    except Exception as e:
        logger.error(f"Error cloning folder: {e}")
        return {"error": str(e)}

# def clone_folder_structure(local_path, alfresco_parent_folder_id, folders_collection, files_collection, access_token):
async def clone_folder_structure(local_path, alfresco_parent_folder_id, access_token):
    for item in os.listdir(local_path):
        item_path = os.path.join(local_path, item)
        if os.path.isdir(item_path):
            new_folder_id = create_folder_in_alfresco(alfresco_parent_folder_id, item)
            
            if new_folder_id:
                folder_doc = FolderMetadata(
                    node_id=new_folder_id,
                    folder_name=item,
                    created_at=datetime.now().isoformat()
                )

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
                # print(response.status_code)

                await folder_doc.insert()
                
                await clone_folder_structure(item_path, new_folder_id, access_token)
        elif os.path.isfile(item_path):
            mime = magic.Magic(mime=True)
            mime_type = mime.from_file(item_path)
            file_size = os.path.getsize(item_path)
            file_summary = extract_file_summary(item_path, mime_type)
            
            file_node_id = upload_file_to_alfresco(alfresco_parent_folder_id, item_path, item)
            
            if file_node_id:
                # alfresco_path = f"http://localhost/share/proxy/alfresco/slingshot/node/content/workspace/SpacesStore/{file_node_id}/{item}"
                alfresco_path = f"http://proxy:8080/share/proxy/alfresco/slingshot/node/content/workspace/SpacesStore/{file_node_id}/{item}"

                
                file_metadata = MongoMetadata(
                    node_id=file_node_id,
                    file_name=item,
                    file_type=os.path.splitext(item)[1][1:].lower(),
                    file_size=file_size,
                    category="N/A",
                    author="N/A",
                    status=random.choice(["trained", "untrained"]),
                    file_summary=file_summary,
                    uploaded_at=datetime.now().isoformat(),
                    alfresco_path=alfresco_path
                )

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
                # print(response.status_code)

                await file_metadata.insert()
            else:
                logger.error(f"Failed to upload file '{item}' to Alfresco.")



@router.post("/api/dms/upload-and-clone-folder/", summary="Upload a ZIP of a folder, unzip, and clone to Alfresco")
async def upload_and_clone_folder(
    parent_name: str = Query("root", description="The name of the parent folder in Alfresco"),
    file: UploadFile = File(...), 
    user_token: dict = Depends(verify_token) 
):
    access_token = user_token["access_token"]
    log_header = {"Authorization": f"Bearer {access_token}"}

    if not file.filename.endswith(".zip"):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a ZIP archive of the folder.")

    with tempfile.TemporaryDirectory(prefix="cloned_folder_") as temp_extract_path:
        temp_zip_path = os.path.join(temp_extract_path, file.filename)

        try:
            with open(temp_zip_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
        finally:
            file.file.close()

        # Unzip the file
        try:
            with zipfile.ZipFile(temp_zip_path, 'r') as zip_ref:

                zip_ref.extractall(temp_extract_path)
                logger.info(f"Successfully unzipped '{file.filename}' to '{temp_extract_path}'")
                try:
                    os.remove(temp_zip_path)
                    logger.info(f"Removed temporary zip file: {temp_zip_path}")
                except OSError as e:
                    logger.warning(f"Could not remove temporary zip file {temp_zip_path}: {e}")
        except zipfile.BadZipFile:
            raise HTTPException(status_code=400, detail="Invalid ZIP file.")
        except Exception as e:
            logger.error(f"Error unzipping file: {e}")
            raise HTTPException(status_code=500, detail=f"Could not process ZIP file: {e}")

        unzipped_items = os.listdir(temp_extract_path)
        folder_to_clone_name = None
        for item in unzipped_items:
            if os.path.isdir(os.path.join(temp_extract_path, item)) and item != file.filename:
                folder_to_clone_name = item
                break
        
        if not folder_to_clone_name:
            
            base_zip_name = os.path.splitext(file.filename)[0] 
            path_to_process_for_cloning = temp_extract_path
            alfresco_root_folder_name_to_create = base_zip_name

        else:
            path_to_process_for_cloning = os.path.join(temp_extract_path, folder_to_clone_name)
            alfresco_root_folder_name_to_create = folder_to_clone_name


        logger.info(f"Identified path for cloning: {path_to_process_for_cloning}")
        logger.info(f"Root folder name for Alfresco: {alfresco_root_folder_name_to_create}")


        if parent_name == "root":
            alfresco_parent_id = PARENT_FOLDER_NODE_ID
        else:
            folder_record = await FolderMetadata.find_one(FolderMetadata.folder_name == parent_name)
            if not folder_record:
                raise HTTPException(status_code=404, detail=f"Alfresco parent folder '{parent_name}' not found.")
            alfresco_parent_id = folder_record.node_id

        root_alfresco_folder_id = create_folder_in_alfresco(alfresco_parent_id, alfresco_root_folder_name_to_create)
        if not root_alfresco_folder_id:
            raise HTTPException(status_code=500, detail="Failed to create root folder in Alfresco for the uploaded content.")

        folder_doc = FolderMetadata(
            node_id=root_alfresco_folder_id,
            folder_name=alfresco_root_folder_name_to_create,
            created_at=datetime.now().isoformat()
        )
        await folder_doc.insert()

        log_data = {
            "user_name": "Admin", "action": f"Created Root Folder: {alfresco_root_folder_name_to_create}",
            "document_name": alfresco_root_folder_name_to_create, "document_id": root_alfresco_folder_id
        }
        response=requests.get(LOGGING_URL, params=log_data, headers=log_header)
        # print("Logging status:",response.status_code)

        await clone_folder_contents_to_alfresco(path_to_process_for_cloning, root_alfresco_folder_id, access_token)

        return {"message": f"Folder '{alfresco_root_folder_name_to_create}' uploaded and cloned successfully."}


async def clone_folder_contents_to_alfresco(local_path_root_of_contents, alfresco_target_parent_folder_id, access_token):
    for item in os.listdir(local_path_root_of_contents):
        item_path = os.path.join(local_path_root_of_contents, item)

        # if item.endswith(".zip") and os.path.isfile(item_path) and item_path.endswith(file.filename): # `file` is from outer scope, careful
        #      continue

        if os.path.isdir(item_path):
            new_folder_id = create_folder_in_alfresco(alfresco_target_parent_folder_id, item)
            if new_folder_id:
                folder_doc = FolderMetadata(node_id=new_folder_id, folder_name=item, created_at=datetime.now().isoformat())
                await folder_doc.insert()
                # Log
                log_header = {"Authorization": f"Bearer {access_token}"}
                log_data = {"user_name":"Admin", "action":"Created Folder", "document_name":item, "document_id":new_folder_id}
                requests.get(LOGGING_URL, params=log_data, headers=log_header)

                await clone_folder_contents_to_alfresco(item_path, new_folder_id, access_token)
        elif os.path.isfile(item_path):

            mime = magic.Magic(mime=True)
            mime_type = mime.from_file(item_path)
            file_size = os.path.getsize(item_path)
            file_summary = extract_file_summary(item_path, mime_type)
            
            file_node_id = upload_file_to_alfresco(alfresco_target_parent_folder_id, item_path, item)
            if file_node_id:
                alfresco_path = f"http://proxy:8080/share/proxy/alfresco/slingshot/node/content/workspace/SpacesStore/{file_node_id}/{item}"
                file_metadata = MongoMetadata(
                    node_id=file_node_id, file_name=item, file_type=os.path.splitext(item)[1][1:].lower(),
                    file_size=file_size, category="N/A", author="N/A", status=random.choice(["trained", "untrained"]),
                    file_summary=file_summary, uploaded_at=datetime.now().isoformat(), alfresco_path=alfresco_path
                )
                await file_metadata.insert()

                log_header = {"Authorization": f"Bearer {access_token}"}
                log_data = {"user_name":"Admin", "action":"Uploaded File", "document_name":item, "document_id":file_node_id}
                requests.get(LOGGING_URL, params=log_data, headers=log_header)
            else:
                logger.error(f"Failed to upload file '{item}' to Alfresco during zip clone.")
