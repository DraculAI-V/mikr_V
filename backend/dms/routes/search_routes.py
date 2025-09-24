import requests
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from core.dependencies import ALFRESCO_URL, admin_headers
# from verify_main import verify_token

router = APIRouter()

class SearchRequest(BaseModel):
    file_name: str

@router.post("/api/dms/search-file")
def search_file(request: SearchRequest,):
# def search_file(request: SearchRequest, user = Depends(verify_token)):
    search_url = f"{ALFRESCO_URL}/api/-default-/public/search/versions/1/search"
    payload = {
        "query": {
            "language": "afts",
            "query": f"cm:name:'*{request.file_name}*'"
        },
        "paging": {
            "maxItems": 100,
            "skipCount": 0
        },
        "include": ["properties"]
    }

    response = requests.post(search_url, headers=admin_headers, json=payload)

    if response.status_code == 200:
        results = response.json()
        if results["list"]["pagination"]["count"] > 0:
            matching_files = []
            for entry in results["list"]["entries"]:
                file_entry = entry["entry"]
                if file_entry.get("isFile", False):
                    file_metadata = {
                        "node_id": file_entry["id"],
                        "name": file_entry["name"],
                        "created_at": file_entry["createdAt"],
                        "modified_at": file_entry["modifiedAt"],
                        "mime_type": file_entry.get("content", {}).get("mimeType", "unknown"),
                        "size": file_entry.get("content", {}).get("sizeInBytes", 0),
                    }
                    matching_files.append(file_metadata)
            return {"files": matching_files}
        else:
            return {"error": "No files found"}
    else:
        raise HTTPException(status_code=response.status_code, detail="Error searching for file")