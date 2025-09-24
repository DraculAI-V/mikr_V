import os
import requests
from fastapi import HTTPException
import base64
import logging
import PyPDF2
import docx2txt
import random
from pathlib import Path
import magic
import mimetypes
from beanie import Document
from typing import Optional, List, Dict, Any, Set
from logging.handlers import RotatingFileHandler
from datetime import datetime
from pymongo import MongoClient
from cmislib.model import CmisClient
from core.model.models import MongoMetadata
# from transformers import pipeline

ALFRESCO_URL = "http://alfresco:8080/alfresco"
# ALFRESCO_URL = "http://localhost:80/alfresco"
DOWNLOAD_FOLDER = os.path.expanduser("~/Downloads")
USERNAME = "BSTC"
PASSWORD = "@bstc123"
AUTH = (USERNAME, PASSWORD)
PARENT_FOLDER_NODE_ID = "7f90de5b-8401-4d16-b4d3-fc6fffaa8e29"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin"
ADMIN_AUTH = (ADMIN_USERNAME, ADMIN_PASSWORD)
CMIS_URL = f"{ALFRESCO_URL}/api/-default-/public/cmis/versions/1.1/atom"
MONGO_CLIENT = MongoClient("mongodb://127.0.0.1:27017/?directConnection=true&serverSelectionTimeoutMS=2000&appName=mongosh+2.4.0")
LOGGING_URL="http://logging:8800/api/logging/dms_logs"
METADATA_LOGGING_URL="http://logging:8800/api/logging/meta_data"

headers = {
    "Authorization": "Basic " + base64.b64encode(f"{USERNAME}:{PASSWORD}".encode()).decode(),
    "Content-Type": "application/json"
}

admin_headers = {
    "Authorization": "Basic " + base64.b64encode(f"{ADMIN_USERNAME}:{ADMIN_PASSWORD}".encode()).decode(),
    "Content-Type": "application/json"
}

STANDARD_FIELDS: Set[str] = {
    "_id", "node_id", "file_name", "file_type", "file_size",
    "category", "author", "status", "file_summary",
    "uploaded_at", "alfresco_path", "last_updated"
}

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

log_filename = os.path.join(LOG_DIR, f"{datetime.now().strftime('%Y-%m-%d')}.log")

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

file_handler = RotatingFileHandler(log_filename, maxBytes=5*1024*1024, backupCount=3, encoding="utf-8")
file_handler.setLevel(logging.INFO)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(console_handler)

def get_cmis_repo():
    client = CmisClient(CMIS_URL, username=ADMIN_USERNAME, password=ADMIN_PASSWORD)
    return client.defaultRepository

def extract_uuid(node_ref: str) -> str:
    if node_ref.startswith("workspace://SpacesStore/"):
        return node_ref.split("/")[-1]
    return node_ref

def create_folder_in_alfresco(parent_folder_id, folder_name):
    create_folder_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{parent_folder_id}/children"
    folder_data = {"name": folder_name, "nodeType": "cm:folder"}

    try:
        response = requests.post(create_folder_url, headers=admin_headers, json=folder_data)
        response.raise_for_status()
        folder_id = response.json()["entry"]["id"]
        logging.info(f"Created folder '{folder_name}' with Node ID: {folder_id} (Status Code: {response.status_code})")
        return folder_id
    except requests.exceptions.RequestException as e:
        logging.error(f"Error creating folder '{folder_name}': {e}")
        return None

def upload_file_to_alfresco(parent_folder_id, file_path, file_name):
    upload_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{parent_folder_id}/children"
    headers_upload = {"Authorization": "Basic " + base64.b64encode(f"{USERNAME}:{PASSWORD}".encode()).decode()}
    admin_headers_upload = {"Authorization": "Basic " + base64.b64encode(f"{ADMIN_USERNAME}:{ADMIN_PASSWORD}".encode()).decode()}

    try:
        with open(file_path, "rb") as file:
            files = {"filedata": (file_name, file)}
            data = {"overwrite": "true"}
            response = requests.post(upload_url, headers=admin_headers_upload, files=files, data=data)
            response.raise_for_status()
            file_id = response.json()["entry"]["id"]
            logger.info(f"Uploaded file '{file_name}' with Node ID: {file_id} (Status Code: {response.status_code})")
            return file_id
    except requests.exceptions.RequestException as e:
        logger.error(f"Error uploading file '{file_name}': {e}")
        logger.error(f"Response: {e.response.text}")
        return None

    
def fetch_file_from_alfresco(node_id):
    
    metadata_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_id}"
    metadata_response = requests.get(metadata_url, headers=admin_headers)
    
    if metadata_response.status_code != 200:
        raise HTTPException(status_code=metadata_response.status_code, detail=f"Error fetching metadata: {metadata_response.text}")

    file_info = metadata_response.json()
    file_name = file_info["entry"]["name"]

    file_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_id}/content"
    response = requests.get(file_url, headers=admin_headers, stream=True)

    if response.status_code == 200:
        content_type = response.headers.get("Content-Type", "")
        extension = mimetypes.guess_extension(content_type) or Path(file_name).suffix

        save_path = os.path.join(DOWNLOAD_FOLDER, file_name)

        with open(save_path, "wb") as file:
            for chunk in response.iter_content(chunk_size=1024):
                file.write(chunk)

        return save_path, content_type
    else:
        raise HTTPException(status_code=response.status_code, detail=f"Error fetching file: {response.text}")

def delete_node(node_id):
    delete_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_id}"
    response = requests.delete(delete_url, headers=admin_headers)
    logging.info(f"Delete response: {response.status_code}")
    return response.status_code, response.text

async def get_file_metadata_from_db(node_id: str):
    # db = MONGO_CLIENT["alfresco_files"]
    # collection = db["files"]
    # file_metadata = collection.find_one({"node_id": node_id})
    file_metadata = await MongoMetadata.find_one(MongoMetadata.node_id == node_id)

    if not file_metadata:
        return {
            "category": "N/A",
            "author": "N/A",
            "status": random.choice(["trained", "untrained"]),
            "file_summary": "N/A",
            "uploaded_at": datetime.now().strftime("%d/%m/%Y"),
            "alfresco_path": "N/A"
        }

    return {
        "category": getattr(file_metadata, "category", "N/A"),
        "author": getattr(file_metadata, "author", "N/A"),
        "status": getattr(file_metadata, "status", random.choice(["trained", "untrained"])),
        "file_summary": getattr(file_metadata, "file_summary", "N/A"),
        "uploaded_at": getattr(file_metadata, "uploaded_at", datetime.now().strftime("%d/%m/%Y")),
        "alfresco_path": getattr(file_metadata, "alfresco_path", "N/A")
    }


def fetch_alfresco_tree(folder_id: str) -> List[Dict[str, Any]]:
    """Enhanced version with MIME type detection and file summary support"""
    files = []
    mime = magic.Magic(mime=True)
    
    def traverse_folder(node_id: str):
        url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_id}/children"
        response = requests.get(url, headers=admin_headers)
        response.raise_for_status()
        
        for entry in response.json()["list"]["entries"]:
            item = entry["entry"]
            if item["isFolder"]:
                traverse_folder(item["id"])
            else:
                temp_path = None
                try:
                    # Download file temporarily for summary extraction
                    content_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{item['id']}/content"
                    temp_path = f"/tmp/{item['name']}"
                    with requests.get(content_url, headers=admin_headers, stream=True) as r:
                        r.raise_for_status()
                        with open(temp_path, 'wb') as f:
                            for chunk in r.iter_content(chunk_size=8192):
                                f.write(chunk)
                    
                    mime_type = mime.from_file(temp_path)
                    file_summary = extract_file_summary(temp_path, mime_type)
                    
                    files.append({
                        "node_id": item["id"],
                        "file_name": item["name"],
                        "created_at": item["createdAt"],
                        "modified_at": item["modifiedAt"],
                        "file_size": item.get("content", {}).get("sizeInBytes", 0),
                        "mime_type": mime_type,
                        "file_summary": file_summary,
                        "temp_path": temp_path
                    })
                except Exception as e:
                    logger.error(f"Error processing file {item['name']}: {str(e)}")
                    files.append({
                        "node_id": item["id"],
                        "file_name": item["name"],
                        "created_at": item["createdAt"],
                        "modified_at": item["modifiedAt"],
                        "file_size": item.get("content", {}).get("sizeInBytes", 0),
                        "mime_type": "application/octet-stream",
                        "file_summary": "",
                        "temp_path": temp_path
                    })
                finally:
                    if temp_path and os.path.exists(temp_path):
                        try:
                            os.remove(temp_path)
                        except Exception as e:
                            logger.error(f"Error cleaning up temp file {temp_path}: {str(e)}")
    
    traverse_folder(folder_id)
    return files

# def fetch_alfresco_tree(folder_id):
#     """Recursively fetch all files from Alfresco with pagination support"""
#     files = []
    
#     def traverse_folder(node_id, skip_count=0, max_items=100):
#         url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_id}/children"
#         params = {
#             "skipCount": skip_count,
#             "maxItems": max_items
#         }
#         response = requests.get(url, headers=admin_headers, params=params)
#         response.raise_for_status()
#         data = response.json()
        
#         for entry in data["list"]["entries"]:
#             item = entry["entry"]
#             if item["isFolder"]:
#                 traverse_folder(item["id"])
#             else:
#                 files.append({
#                     "node_id": item["id"],
#                     "file_name": item["name"],
#                     "created_at": item["createdAt"],
#                     "modified_at": item["modifiedAt"],
#                     "size": item.get("content", {}).get("sizeInBytes", 0),
#                     "mime_type": item.get("content", {}).get("mimeType", "")
#                 })
        
#         # Handle pagination
#         total_items = data["list"]["pagination"]["totalItems"]
#         if skip_count + max_items < total_items:
#             traverse_folder(node_id, skip_count + max_items, max_items)
    
#     traverse_folder(folder_id)
#     return files


def format_metadata_response(doc: MongoMetadata) -> Dict[str, Any]:
    def format_date(date_val):
        if isinstance(date_val, str):
            try:
                parsed_date = datetime.fromisoformat(date_val.replace("Z", "+00:00"))
                return parsed_date.strftime("%d/%m/%Y")
            except ValueError:
                return date_val # Return original if not a valid ISO format
        elif isinstance(date_val, datetime):
            return date_val.strftime("%d/%m/%Y")
        return date_val

    doc_dict = doc.model_dump()

    response = {
        "_id": str(doc_dict.get("_id")) if doc_dict.get("_id") else None, # Handle if _id is somehow None
        "node_id": doc_dict.get("node_id"),
        "file_name": doc_dict.get("file_name"),
        "file_type": doc_dict.get("file_type"),
        "file_size": doc_dict.get("file_size"),
        "category": doc_dict.get("category") if doc_dict.get("category") is not None else "N/A",
        "author": doc_dict.get("author") if doc_dict.get("author") is not None else "N/A",
        "status": doc_dict.get("status") if doc_dict.get("status") is not None else "untrained",
        "file_summary": doc_dict.get("file_summary"), # Will be None if not present or None
        "uploaded_at": format_date(doc_dict.get("uploaded_at")),
        "alfresco_path": doc_dict.get("alfresco_path"),
    }
    if "last_updated" in doc_dict:
        response["last_updated"] = format_date(doc_dict.get("last_updated"))

    current_additional_attrs = {}
    for k, v in doc_dict.items():
        if k not in STANDARD_FIELDS and not k.startswith("_"):
            current_additional_attrs[k] = v

    if current_additional_attrs:
        response["additionalAttributes"] = current_additional_attrs

    return response

# def format_metadata_response(doc):
    
#     def format_date(date):
#         if isinstance(date, str):
#             try:
#                 parsed_date = datetime.fromisoformat(date)
#                 return parsed_date.strftime("%d/%m/%Y")
#             except ValueError:
#                 return date
#         elif isinstance(date, datetime):
#             return date.strftime("%d/%m/%Y")
#         return date

#     response = {
#         "_id": str(doc["_id"]),
#         "node_id": doc["node_id"],
#         "file_name": doc["file_name"],
#         "file_type": doc["file_type"],
#         "file_size": doc["file_size"],
#         "category": doc.get("category", "N/A"),
#         "author": doc.get("author", "N/A"),
#         "status": doc.get("status", "untrained"),
#         "file_summary": doc.get("file_summary"),
#         "uploaded_at": format_date(doc["uploaded_at"]),
#         "alfresco_path": doc["alfresco_path"],
#         "last_updated": format_date(doc.get("last_updated")),
#         "additionalAttributes": {}
#     }
    
#     if isinstance(response["last_updated"], dict) and "$date" in response["last_updated"]:
#         response["last_updated"] = format_date(response["last_updated"]["$date"])
    
#     additional_attrs = {
#         k: v for k, v in doc.items()
#         if k not in STANDARD_FIELDS and not k.startswith("_")
#     }
    
#     if "additionalAttributes" in additional_attrs:
#         nested_attrs = additional_attrs.pop("additionalAttributes")
#         additional_attrs.update(nested_attrs)
    
#     response["additionalAttributes"] = additional_attrs
#     return response


def format_db_document_direct(raw_doc: Dict[str, Any]) -> Dict[str, Any]:
    """
    Formats a raw MongoDB document directly for API response.
    - Stringifies _id.
    - Formats datetime objects/ISO strings in 'uploaded_at' or 'last_updated' fields.
    - Includes only fields present in the raw document.
    - Does NOT add default values like "N/A" or "untrained" for missing fields or nulls.
    - Omits 'additionalAttributes' from the response if it's not present, null, or empty in the raw document.
    """
    if not raw_doc:
        return {}

    response_payload = {}
    processed_additional_attributes = None # Temp store for additionalAttributes

    for key, value in raw_doc.items():
        if key == "_id":
            response_payload[key] = str(value)
        elif key == "additionalAttributes":
            if isinstance(value, dict) and value:
                processed_additional_attributes = value 
        elif key in ("uploaded_at", "last_updated") and value is not None:
            if isinstance(value, str):
                try: 
                    parsed_date = datetime.fromisoformat(value.replace("Z", "+00:00"))
                    response_payload[key] = parsed_date.strftime("%d/%m/%Y")
                except ValueError: 
                    response_payload[key] = value
            elif isinstance(value, datetime): 
                response_payload[key] = value.strftime("%d/%m/%Y")
            else:
                response_payload[key] = value
        else:
            response_payload[key] = value
            
    if processed_additional_attributes: # This checks if it's not None (i.e., was a non-empty dict)
        response_payload["additionalAttributes"] = processed_additional_attributes
            
    return response_payload


# def format_db_document_direct(raw_doc: Dict[str, Any]) -> Dict[str, Any]:
#     """
#     Formats a raw MongoDB document directly for API response.
#     - Stringifies _id.
#     - Formats datetime objects/ISO strings in 'uploaded_at' or 'last_updated' fields.
#     - Includes only fields present in the raw document.
#     - Does NOT add default values like "N/A" or "untrained" for missing fields or nulls.
#     """
#     if not raw_doc:
#         return {}

#     response_payload = {}

#     for key, value in raw_doc.items():
#         if key == "_id":
#             response_payload[key] = str(value)
#         elif key in ("uploaded_at", "last_updated") and value is not None:
#             if isinstance(value, str):
#                 try: 
#                     parsed_date = datetime.fromisoformat(value.replace("Z", "+00:00"))
#                     response_payload[key] = parsed_date.strftime("%d/%m/%Y")
#                 except ValueError: 
#                     response_payload[key] = value # Keep as is if not parsable ISO string
#             elif isinstance(value, datetime): 
#                 response_payload[key] = value.strftime("%d/%m/%Y")
#             else:
#                 response_payload[key] = value # Keep as is if not str or datetime
#         else:
#             # For all other fields, including those that are null in the DB (like file_size: null),
#             # take the value as is.
#             response_payload[key] = value
            
#     return response_payload


# summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

# def extract_file_summary(file_path: str, mime_type: str) -> Optional[str]:
#     try:
#         if mime_type == "application/pdf":
#             with open(file_path, "rb") as f:
#                 reader = PyPDF2.PdfReader(f)
#                 text = " ".join([page.extract_text() for page in reader.pages[:3]])
#                 return summarize_text(text)

#         elif mime_type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", 
#                           "application/msword"]:
            # text = docx2txt.process(file_path)
#             return summarize_text(text)
        
#         return None

#     except Exception as e:
#         logger.error(f"Error extracting file summary: {str(e)}")
#         return None

# def summarize_text(text: str) -> str:
#     if len(text) < 100:
#         return text
    
#     summary = summarizer(text, max_length=100, min_length=50, do_sample=False)
#     return summary[0]['summary_text']

def extract_file_summary(file_path: str, mime_type: str) -> Optional[str]:
    try:
        if mime_type == "application/pdf":
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                text = " ".join([page.extract_text() for page in reader.pages[:3]])
                return text[:500]
        elif mime_type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", 
                          "application/msword"]:
            text = docx2txt.process(file_path)
            return text[:500]
        return "N/A"
    except Exception as e:
        logger.error(f"Error extracting file summary: {str(e)}")
        return "n/a"

__all__=[
    "logger",
    "ALFRESCO_URL",
    "DOWNLOAD_FOLDER",
    "AUTH",
    "ADMIN_AUTH",
    "PARENT_FOLDER_NODE_ID",
    "CMIS_URL",
    "MONGO_CLIENT",
    "LOGGING_URL",
    "METADATA_LOGGING_URL",
    "STANDARD_FIELDS",
    "headers",
    "admin_headers",
    "create_folder_in_alfresco",
    "upload_file_to_alfresco",
    "fetch_file_from_alfresco",
    "delete_node",
    "get_file_metadata_from_db",
    "format_metadata_response",
    "format_db_document_direct",
    "extract_file_summary",
    "fetch_alfresco_tree"
]