from fastapi import APIRouter, UploadFile, File, HTTPException
from datetime import datetime
import os
import requests
from bson import ObjectId
from core.model.models import MongoMetadata
from services.dms.core.dependencies import upload_file_to_alfresco, PARENT_FOLDER_NODE_ID, ALFRESCO_URL, MONGO_CLIENT, LOGGING_URL, logger, extract_file_summary
import magic
from typing import Optional
import random

router = APIRouter()

@router.post("/upload-file/", summary="Upload a file to Alfresco and save metadata", response_model=MongoMetadata)
async def upload_file(file: UploadFile = File(...)):
    try:
        file_location = f"/tmp/{file.filename}"
        with open(file_location, "wb") as f:
            f.write(await file.read())
        
        mime = magic.Magic(mime=True)
        mime_type = mime.from_file(file_location)
        file_size = os.path.getsize(file_location)
        
        file_summary = extract_file_summary(file_location, mime_type)
        
        file_node_id = upload_file_to_alfresco(PARENT_FOLDER_NODE_ID, file_location, file.filename)
        os.remove(file_location)

        alfresco_path = f"http://localhost/share/proxy/alfresco/slingshot/node/content/workspace/SpacesStore/{file_node_id}/{file.filename}"

        metadata = {
            "node_id": file_node_id,
            "file_name": file.filename,
            "file_type": os.path.splitext(file.filename)[1][1:].lower(),
            "file_size": file_size,
            "category":"N/A",
            "author": "N/A",
            "status":random.choice(["trained", "untrained"]),
            "file_summary": file_summary,
            "uploaded_at": datetime.now().isoformat(),
            "alfresco_path": alfresco_path,
            # "mime_type": mime_type
        }

        db = MONGO_CLIENT["alfresco_files"]
        collection = db["files"]
        
        result = collection.insert_one(metadata)
        inserted_id = result.inserted_id

        inserted_document = collection.find_one({"_id": inserted_id})
        inserted_document["_id"] = str(inserted_document["_id"])

        return MongoMetadata(**inserted_document)

    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        if os.path.exists(file_location):
            os.remove(file_location)
        raise HTTPException(status_code=500, detail=str(e))










# @router.post("/upload-file/", summary="Upload a file to Alfresco and save metadata", response_model=MongoMetadata)
# async def upload_file(file: UploadFile = File(...)):
#     try:
#         file_location = f"/tmp/{file.filename}"
#         with open(file_location, "wb") as f:
#             f.write(await file.read())
        
#         file_node_id = upload_file_to_alfresco(PARENT_FOLDER_NODE_ID, file_location, file.filename)
#         os.remove(file_location)

#         alfresco_path = f"http://localhost/share/proxy/alfresco/slingshot/node/content/workspace/SpacesStore/{file_node_id}/{file.filename}"

#         metadata = {
#             "node_id": file_node_id,
#             "file_name": file.filename,
#             "uploaded_at": datetime.now().isoformat(),
#             "alfresco_path": alfresco_path
#         }

#         # log_data = {
#         #     "user_name":"admin",
#         #     "action":"Upload",
#         #     "document_name":file.filename,
#         #     "document_id":file_node_id
#         # }

#         # requests.get(LOGGING_URL,log_data)

#         db = MONGO_CLIENT["alfresco_files"]
#         collection = db["files"]
        
#         result = collection.insert_one(metadata)
#         inserted_id = result.inserted_id

#         inserted_document = collection.find_one({"_id": inserted_id})

#         inserted_document["_id"] = str(inserted_document["_id"])

#         return MongoMetadata(**inserted_document)

#     except Exception as e:
#         logger.error(f"Upload error: {str(e)}")
#         if os.path.exists(file_location):
#             os.remove(file_location)
#         raise HTTPException(status_code=500, detail=str(e))
