import requests
from fastapi import APIRouter, HTTPException, Query, Path as APIPath, Depends
from pathlib import Path
from core.dependencies import ALFRESCO_URL, admin_headers, headers, logger, get_file_metadata_from_db
# from verify_main import verify_token

router=APIRouter()

@router.get("/api/dms/list-folder/")
def list_folder_contents(folder_id: str = Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder")):
# def list_folder_contents(folder_id: str = Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder"), user = Depends(verify_token)):
    list_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{folder_id}/children"

    try:
        response = requests.get(list_url, headers=admin_headers)
        response.raise_for_status()
        data = response.json()

        folders = []
        files = []

        for entry in data["list"]["entries"]:
            item = entry["entry"]
            if item["isFolder"]:
                folders.append({
                    "name": item["name"],
                    "node_id": item["id"]
                })
            else:
                file_type = Path(item["name"]).suffix.lower()[1:]
                file_size = item.get("content", {}).get("sizeInBytes", 0)
                
                db_metadata = get_file_metadata_from_db(item["id"])

                files.append({
                    "node_id": item["id"],
                    "file_name": item["name"],
                    "file_type": file_type,
                    "file_size": file_size,
                    "category": db_metadata["category"],
                    "author": db_metadata["author"],
                    "status": db_metadata["status"],
                    "file_summary": db_metadata["file_summary"],
                    "uploaded_at": db_metadata["uploaded_at"],
                    "alfresco_path": db_metadata["alfresco_path"],
                    "created_at": item.get("createdAt", ""),
                    "modified_at": item.get("modifiedAt", "")
                })

        logger.info(f"Retrieved contents of folder: {folder_id} (Status Code: {response.status_code})")
        return {
            "folder_id": folder_id,
            "folders": folders,
            "files": files
        }

    except requests.exceptions.RequestException as e:
        logger.error(f"Error retrieving folder {folder_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch folder contents")


@router.get("/api/dms/recursive-list-folder/")
def recursive_list_folder_contents(folder_id="7f90de5b-8401-4d16-b4d3-fc6fffaa8e29"):
# def recursive_list_folder_contents(folder_id="7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", user = Depends(verify_token)):
# def recursive_list_folder_contents(folder_id: str = APIPath(..., description="The node ID of the folder")):
    try:
        def fetch_contents_recursively(folder_id):
            list_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{folder_id}/children"
            response = requests.get(list_url, headers=admin_headers)
            response.raise_for_status()
            data = response.json()

            folders = []
            files = []

            for entry in data["list"]["entries"]:
                item = entry["entry"]
                if item["isFolder"]:
                    subfolder_contents = fetch_contents_recursively(item["id"])
                    folders.append({
                        "name": item["name"],
                        "nodeId": item["id"],
                        "subfolders": subfolder_contents["folders"],
                        "files": subfolder_contents["files"]
                    })
                else:
                    # Get basic info from Alfresco
                    file_type = Path(item["name"]).suffix.lower()[1:]
                    file_size = item.get("content", {}).get("sizeInBytes", 0)
                    
                    # Get additional metadata from MongoDB
                    db_metadata = get_file_metadata_from_db(item["id"])

                    files.append({
                        "node_id": item["id"],
                        "file_name": item["name"],
                        "file_type": file_type,
                        "file_size": file_size,
                        "category": db_metadata["category"],
                        "author": db_metadata["author"],
                        "status": db_metadata["status"],
                        "file_summary": db_metadata["file_summary"],
                        "uploaded_at": db_metadata["uploaded_at"],
                        "alfresco_path": db_metadata["alfresco_path"],
                        "created_at": item.get("createdAt", ""),
                        "modified_at": item.get("modifiedAt", "")
                    })

            return {"folders": folders, "files": files}

        contents = fetch_contents_recursively(folder_id)
        return {
            "folder_id": folder_id,
            "contents": contents
        }

    except requests.exceptions.RequestException as e:
        logger.error(f"Error retrieving folder {folder_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch folder contents")


@router.get("/api/dms/recursive-folders-list/")
def recursive_list_folders(folder_id="7f90de5b-8401-4d16-b4d3-fc6fffaa8e29"):
# def recursive_list_folders(folder_id="7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", user = Depends(verify_token)):
    try:
        def fetch_folders_recursively(folder_id):
            list_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{folder_id}/children"
            response = requests.get(list_url, headers=admin_headers)
            response.raise_for_status()
            data = response.json()

            folders = []

            for entry in data["list"]["entries"]:
                item = entry["entry"]
                if item["isFolder"]:
                    subfolders = fetch_folders_recursively(item["id"])
                    folders.append({
                        "name": item["name"],
                        "nodeId": item["id"],
                        "subfolders": subfolders
                    })

            return folders

        folder_structure = fetch_folders_recursively(folder_id)
        return {
            "folder_id": folder_id,
            "folder_structure": folder_structure
        }

    except requests.exceptions.RequestException as e:
        logger.error(f"Error retrieving folder {folder_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch folder structure")


@router.get("/api/dms/last-uploaded-file/")
def get_last_uploaded_file(folder_id: str = Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder")):
# def get_last_uploaded_file(folder_id: str = Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder"), user = Depends(verify_token)):
    try:
        folder_contents = list_folder_contents(folder_id)
        
        if not folder_contents.get("files"):
            raise HTTPException(status_code=404, detail="No files found in the folder")

        files_with_metadata = []
        for file_info in folder_contents["files"]:
            try:
                db_metadata = get_file_metadata_from_db(file_info["node_id"])
                files_with_metadata.append({
                    "node_id": file_info["node_id"],
                    "file_name": file_info["file_name"],
                    "file_type": file_info["file_type"],
                    "uploaded_at": db_metadata["uploaded_at"],
                    "created_at": file_info["created_at"]
                })
            except KeyError as e:
                logger.warning(f"Skipping file due to missing field: {e}")
                continue

        if not files_with_metadata:
            raise HTTPException(status_code=404, detail="No valid files found")

        # Sort by uploaded_at from MongoDB
        files_with_metadata.sort(key=lambda x: x["uploaded_at"], reverse=True)

        return files_with_metadata[0]

    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error fetching last uploaded file: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    

@router.get("/api/dms/last-n-uploaded-files/")
def get_last_n_uploaded_files(
    folder_id: str= Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder (default:feb2ff9c-fa9f-441f-9457-6a8feae84b85)"),
    n: int = Query(..., description="Number of last uploaded files to retrieve", gt=0)
):
# def get_last_n_uploaded_files(
#     folder_id: str= Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder (default:feb2ff9c-fa9f-441f-9457-6a8feae84b85)"),
#     n: int = Query(..., description="Number of last uploaded files to retrieve", gt=0),
#     user = Depends(verify_token)
# ):
    try:
        folder_contents = list_folder_contents(folder_id)
        
        if "files" not in folder_contents:
            raise HTTPException(status_code=404, detail="No files found in the folder")

        files = folder_contents["files"]

        if not files:
            raise HTTPException(status_code=404, detail="No files found in the folder")

        files_with_metadata = []
        for file_info in files:
            metadata_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{file_info['node_id']}"
            metadata_response = requests.get(metadata_url, headers=admin_headers)
            
            if metadata_response.status_code == 200:
                file_metadata = metadata_response.json()["entry"]
                files_with_metadata.append({
                    "node_id": file_info["node_id"],
                    "file_name": file_info["file_name"],
                    "fileType": Path(file_info["file_name"]).suffix.lower()[1:],
                    "created_at": file_metadata["createdAt"]
                })

        # Sort files by creation date in descending order
        files_with_metadata.sort(key=lambda x: x["created_at"], reverse=True)

        # Ensure 'n' does not exceed the number of files available
        n = min(n, len(files_with_metadata))

        # Get the last 'n' uploaded files
        last_n_files = files_with_metadata[:n]

        return {
            "folder_id": folder_id,
            "last_n_files": last_n_files
        }

    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error fetching last {n} uploaded files: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
    

@router.get("/api/dms/recursive-last-n-uploaded-files/")
def get_recursive_last_n_uploaded_files(
    folder_id: str = Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder"),
    n: int = Query(..., description="Number of last uploaded files to retrieve", gt=0)
):
# def get_recursive_last_n_uploaded_files(
#     folder_id: str = Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder"),
#     n: int = Query(..., description="Number of last uploaded files to retrieve", gt=0),
#     user = Depends(verify_token)
# ):
    try:
        def fetch_files_recursively(folder_id):
            list_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{folder_id}/children"
            response = requests.get(list_url, headers=admin_headers)
            response.raise_for_status()
            data = response.json()

            files = []

            for entry in data["list"]["entries"]:
                item = entry["entry"]
                if not item["isFolder"]:
                    file_type = Path(item["name"]).suffix.lower()[1:]
                    file_size = item.get("content", {}).get("sizeInBytes", 0)
                    
                    db_metadata = get_file_metadata_from_db(item["id"])

                    files.append({
                        "node_id": item["id"],
                        "file_name": item["name"],
                        "file_type": file_type,
                        "file_size": file_size,
                        "category": db_metadata["category"],
                        "author": db_metadata["author"],
                        "status": db_metadata["status"],
                        "file_summary": db_metadata["file_summary"],
                        "uploaded_at": db_metadata["uploaded_at"],
                        "alfresco_path": db_metadata["alfresco_path"],
                        "created_at": item.get("createdAt", ""),
                        "modified_at": item.get("modifiedAt", "")
                    })

                else:
                    subfolder_files = fetch_files_recursively(item["id"])
                    files.extend(subfolder_files)

            return files

        all_files = fetch_files_recursively(folder_id)

        if not all_files:
            raise HTTPException(status_code=404, detail="No files found in the folder or its subfolders")

        all_files.sort(key=lambda x: x["uploaded_at"], reverse=True)
        n = min(n, len(all_files))

        return {
            "folder_id": folder_id,
            "last_n_files": all_files[:n]
        }

    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching recursive last {n} uploaded files: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch folder contents")
    

@router.get("/api/dms/files-by-type/")
def get_files_by_type(
    folder_id: str = Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder (default:feb2ff9c-fa9f-441f-9457-6a8feae84b85)"),
    file_type: str = Query(..., description="The file type to filter by (e.g., docx, ppt, txt, jpg, etc.)")
):
# def get_files_by_type(
#     folder_id: str = Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder (default:feb2ff9c-fa9f-441f-9457-6a8feae84b85)"),
#     file_type: str = Query(..., description="The file type to filter by (e.g., docx, ppt, txt, jpg, etc.)"),
#     user = Depends(verify_token)
# ):
    try:
        folder_contents = list_folder_contents(folder_id)

        if "files" not in folder_contents:
            raise HTTPException(status_code=404, detail="No files found in the folder")

        files = folder_contents["files"]

        if not files:
            raise HTTPException(status_code=404, detail="No files found in the folder")

        filtered_files = []
        for file_info in files:
            metadata_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{file_info['node_id']}"
            metadata_response = requests.get(metadata_url, headers=admin_headers)

            if metadata_response.status_code == 200:
                file_metadata = metadata_response.json()["entry"]
                file_name = file_metadata["name"]
                mime_type = file_metadata.get("content", {}).get("mimeType", "")

                if Path(file_name).suffix.lower() == f".{file_type.lower()}":
                    filtered_files.append({
                        "node_id": file_info["node_id"],
                        "name": file_name,
                        "fileType": Path(file_name).suffix.lower()[1:],
                        "created_at": file_metadata["createdAt"],
                        "mime_type": mime_type,
                    })

        if not filtered_files:
            raise HTTPException(status_code=404, detail=f"No files of type '{file_type}' found in the folder")

        return {
            "folder_id": folder_id,
            "file_type": file_type,
            "filtered_files": filtered_files
        }

    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error fetching files by type '{file_type}': {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/api/dms/recursive-files-by-type/")
def get_recursive_files_by_type(
    folder_id: str = Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder"),
    file_type: str = Query(..., description="The file type to filter by (e.g., docx, ppt, txt, jpg, etc.)")
):
# def get_recursive_files_by_type(
#     folder_id: str = Query("7f90de5b-8401-4d16-b4d3-fc6fffaa8e29", description="The node ID of the folder"),
#     file_type: str = Query(..., description="The file type to filter by (e.g., docx, ppt, txt, jpg, etc.)"),
#     user = Depends(verify_token)
# ):
    try:
        def fetch_files_recursively(folder_id):
            list_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{folder_id}/children"
            response = requests.get(list_url, headers=admin_headers)
            response.raise_for_status()
            data = response.json()

            files = []

            for entry in data["list"]["entries"]:
                item = entry["entry"]
                if not item["isFolder"]:
                    # Get basic info from Alfresco
                    current_file_type = Path(item["name"]).suffix.lower()[1:]
                    if current_file_type == file_type.lower():
                        file_size = item.get("content", {}).get("sizeInBytes", 0)
                        
                        # Get additional metadata from MongoDB
                        db_metadata = get_file_metadata_from_db(item["id"])

                        files.append({
                            "node_id": item["id"],
                            "file_name": item["name"],
                            "file_type": current_file_type,
                            "file_size": file_size,
                            "category": db_metadata["category"],
                            "author": db_metadata["author"],
                            "status": db_metadata["status"],
                            "file_summary": db_metadata["file_summary"],
                            "uploaded_at": db_metadata["uploaded_at"],
                            "alfresco_path": db_metadata["alfresco_path"],
                            "created_at": item.get("createdAt", ""),
                            "modified_at": item.get("modifiedAt", "")
                        })
                else:
                    subfolder_files = fetch_files_recursively(item["id"])
                    files.extend(subfolder_files)

            return files

        filtered_files = fetch_files_recursively(folder_id)

        if not filtered_files:
            raise HTTPException(status_code=404, detail=f"No files of type '{file_type}' found")

        return {
            "folder_id": folder_id,
            "file_type": file_type,
            "filtered_files": filtered_files
        }

    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error fetching recursive files by type '{file_type}': {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
    

@router.get("/api/dms/files-by-creator/{creator}")
def get_files_by_creator(creator: str):
# def get_files_by_creator(creator: str, user = Depends(verify_token)):
    search_url = f"{ALFRESCO_URL}/api/-default-/public/search/versions/1/search"
    payload = {
        "query": {
            "language": "afts",
            "query": f"cm:creator:\"{creator}\""
        },
        "paging": {
            "maxItems": 100,
            "skipCount": 0
        },
        "include": ["properties"]
    }

    try:
        response = requests.post(search_url, headers=admin_headers, json=payload)
        response.raise_for_status()
        results = response.json()
        files = []

        if results["list"]["pagination"]["count"] > 0:
            for entry in results["list"]["entries"]:
                item = entry["entry"]
                if item.get("isFile", False):
                    # Get additional metadata from MongoDB
                    db_metadata = get_file_metadata_from_db(item["id"])
                    
                    files.append({
                        "node_id": item["id"],
                        "file_name": item["name"],
                        "file_type": Path(item["name"]).suffix.lower()[1:],
                        "file_size": item.get("content", {}).get("sizeInBytes", 0),
                        "category": db_metadata["category"],
                        "author": db_metadata["author"],
                        "status": db_metadata["status"],
                        "file_summary": db_metadata["file_summary"],
                        "uploaded_at": db_metadata["uploaded_at"],
                        "alfresco_path": db_metadata["alfresco_path"],
                        "created_at": item.get("createdAt", ""),
                        "modified_at": item.get("modifiedAt", "")
                    })

        return {
            "creator": creator,
            "files": files
        }

    except requests.exceptions.RequestException as e:
        logger.error(f"Error retrieving files for creator '{creator}': {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve files for creator '{creator}'")