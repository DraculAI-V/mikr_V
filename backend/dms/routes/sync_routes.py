from fastapi import APIRouter, HTTPException, BackgroundTasks
import requests
from datetime import datetime
from pathlib import Path
from typing import Any, Dict
import magic
import os
from pymongo import UpdateOne, UpdateMany
from core.dependencies import PARENT_FOLDER_NODE_ID, ALFRESCO_URL, MONGO_CLIENT, admin_headers, logger, fetch_alfresco_tree, extract_file_summary
from core.model.models import MongoMetadata

router = APIRouter()

def create_metadata_dict(file_data: Dict[str, Any]) -> Dict[str, Any]:
    """Create a properly structured metadata dictionary using MongoMetadata model"""
    file_type = Path(file_data["file_name"]).suffix.lower()[1:] if "." in file_data["file_name"] else ""
    
    metadata = {
        "node_id": file_data["node_id"],
        "file_name": file_data["file_name"],
        "file_type": file_type,
        "file_size": file_data["file_size"],
        "category": "N/A",
        "author": "N/A",
        "status": "untrained",
        "file_summary": file_data.get("file_summary", ""),
        "uploaded_at": datetime.utcnow().isoformat(),
        "alfresco_path": f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{file_data['node_id']}/content",
        "deleted": False
    }
    
    MongoMetadata(**metadata)
    
    return metadata

# @router.post("/sync-alfresco-with-db", status_code=202)
# async def sync_alfresco_with_db(background_tasks: BackgroundTasks):
#     """Synchronize MongoDB with Alfresco filesystem"""
#     background_tasks.add_task(perform_sync)
#     return {"message": "Synchronization started in background"}

# async def perform_sync():
#     try:
#         db = MONGO_CLIENT["alfresco_files"]
#         collection = db["files"]
        
#         alfresco_files = fetch_alfresco_tree(PARENT_FOLDER_NODE_ID)
#         alfresco_node_ids = {f["node_id"] for f in alfresco_files}
        
#         db_records = list(collection.find({}, {"node_id": 1}))
#         db_node_ids = {r["node_id"] for r in db_records}
        
#         extra_in_db = set()
#         missing_in_db = alfresco_node_ids - db_node_ids
        
#         for node_id in db_node_ids - alfresco_node_ids:
#             try:
#                 metadata_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_id}"
#                 response = requests.get(metadata_url, headers=admin_headers)
#                 if response.status_code != 200:
#                     extra_in_db.add(node_id)
#             except Exception:
#                 extra_in_db.add(node_id)
        
#         operations = []
        
#         if extra_in_db:
#             operations.append(UpdateMany(
#                 {"node_id": {"$in": list(extra_in_db)}},
#                 {"$set": {"deleted": True, "deleted_at": datetime.utcnow()}}
#             ))
        
#         for file in alfresco_files:
#             if file["node_id"] in missing_in_db:
#                 metadata = create_metadata_dict(file)
#                 operations.append(UpdateOne(
#                     {"node_id": file["node_id"]},
#                     {"$setOnInsert": metadata},
#                     upsert=True
#                 ))
        
#         if operations:
#             result = collection.bulk_write(operations)
#             logger.info(f"Sync completed: {result.bulk_api_result}")
#         else:
#             logger.info("Sync completed: No changes needed")
            
#         return {
#             "deleted_count": len(extra_in_db),
#             "added_count": len(missing_in_db),
#             "total_files": len(alfresco_files)
#         }
        
#     except Exception as e:
#         logger.error(f"Sync failed: {str(e)}")
#         raise HTTPException(500, "Synchronization failed")

@router.post("/sync-alfresco-with-db", status_code=202)
async def sync_alfresco_with_db(background_tasks: BackgroundTasks):
    """
    Synchronize MongoDB with Alfresco filesystem:
    1. Creates DB entries for files that exist in Alfresco but not in MongoDB
    2. Removes DB entries for files that don't exist in Alfresco
    3. Returns sync statistics
    """
    background_tasks.add_task(perform_sync)
    return {"message": "Synchronization started in background"}

async def perform_sync():
    try:
        db = MONGO_CLIENT["alfresco_files"]
        collection = db["files"]
        
        alfresco_files = fetch_alfresco_tree(PARENT_FOLDER_NODE_ID)
        alfresco_node_ids = {f["node_id"] for f in alfresco_files}
        
        db_records = list(collection.find({}, {"node_id": 1}))
        db_node_ids = {r["node_id"] for r in db_records}
        
        extra_in_db = set()
        missing_in_db = alfresco_node_ids - db_node_ids
        
        for node_id in db_node_ids - alfresco_node_ids:
            try:
                metadata_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_id}"
                response = requests.get(metadata_url, headers=admin_headers)
                if response.status_code != 200:
                    extra_in_db.add(node_id)
            except Exception:
                extra_in_db.add(node_id)
        
        operations = []
        
        if extra_in_db:
            operations.append(UpdateMany(
                {"node_id": {"$in": list(extra_in_db)}},
                {"$set": {"deleted": True, "deleted_at": datetime.utcnow()}}
            ))
        
        for file in alfresco_files:
            if file["node_id"] in missing_in_db:
                mime = file["mime_type"]
                file_location = f"/tmp/{file['file_name']}"
                operations.append(UpdateOne(
                    {"node_id": file["node_id"]},
                    {"$setOnInsert": {
                        "node_id": file["node_id"],
                        "file_name": file["file_name"],
                        "file_type": Path(file["file_name"]).suffix.lower()[1:] if "." in file["file_name"] else "",
                        "file_size": file.get("size", 0),
                        "uploaded_at": datetime.utcnow(),
                        "status": "untrained",
                        "category": "N/A",
                        "author": "N/A",
                        "file_summary": extract_file_summary(file_location, mime),
                        "alfresco_path": f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{file['node_id']}/content",
                        "deleted": False  # Explicitly set to False for new records
                    }},
                    upsert=True
                ))
        
        # Step 5: Execute bulk operations
        if operations:
            result = collection.bulk_write(operations)
            logger.info(f"Sync completed: {result.bulk_api_result}")
        else:
            logger.info("Sync completed: No changes needed")
            
        return {
            "deleted_count": len(extra_in_db),
            "added_count": len(missing_in_db),
            "total_files": len(alfresco_files)
        }
        
    except Exception as e:
        logger.error(f"Sync failed: {str(e)}")
        raise HTTPException(500, "Synchronization failed")
    

@router.post("/api/dms/cleanup-deleted", status_code=202)
async def cleanup_deleted_documents(background_tasks: BackgroundTasks):
    """
    Permanently remove documents marked as deleted after verification
    """
    background_tasks.add_task(perform_cleanup)
    return {"message": "Cleanup started in background"}

async def perform_cleanup():
    db = MONGO_CLIENT["alfresco_files"]
    collection = db["files"]
    
    deleted_docs = collection.find({"deleted": True})
    
    for doc in deleted_docs:
        try:
            metadata_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{doc['node_id']}"
            response = requests.get(metadata_url, headers=admin_headers)
            if response.status_code == 404:
                collection.delete_one({"_id": doc["_id"]})
        except Exception as e:
            logger.error(f"Error verifying deleted document {doc['node_id']}: {str(e)}")