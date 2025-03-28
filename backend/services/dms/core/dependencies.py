import os
import requests
from fastapi import HTTPException
import base64
import logging
import PyPDF2
import math
import docx2txt
import nltk
import random
from pathlib import Path
import mimetypes
from typing import Optional
from logging.handlers import RotatingFileHandler
from datetime import datetime
from pymongo import MongoClient
from cmislib.model import CmisClient
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer

ALFRESCO_URL = "http://localhost:80/alfresco"
DOWNLOAD_FOLDER = os.path.expanduser("~/Downloads")
USERNAME = "BSTC"
PASSWORD = "@bstc123"
AUTH = (USERNAME, PASSWORD)
PARENT_FOLDER_NODE_ID = "feb2ff9c-fa9f-441f-9457-6a8feae84b85"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin"
ADMIN_AUTH = (ADMIN_USERNAME, ADMIN_PASSWORD)
CMIS_URL = f"{ALFRESCO_URL}/api/-default-/public/cmis/versions/1.1/atom"
MONGO_CLIENT = MongoClient("mongodb://127.0.0.1:27017/?directConnection=true&serverSelectionTimeoutMS=2000&appName=mongosh+2.4.0")
LOGGING_URL="http://192.168.1.39:8000/dms_logs"

headers = {
    "Authorization": "Basic " + base64.b64encode(f"{USERNAME}:{PASSWORD}".encode()).decode(),
    "Content-Type": "application/json"
}

admin_headers = {
    "Authorization": "Basic " + base64.b64encode(f"{ADMIN_USERNAME}:{ADMIN_PASSWORD}".encode()).decode(),
    "Content-Type": "application/json"
}

STANDARD_FIELDS = {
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

def get_file_metadata_from_db(node_id: str):
    db = MONGO_CLIENT["alfresco_files"]
    collection = db["files"]
    file_metadata = collection.find_one({"node_id": node_id})
    
    if not file_metadata:
        return {
            "category": "N/A",
            "author": "N/A",
            "status": random.choice(["trained", "untrained"]),
            "file_summary": "N/A"
        }
    
    return {
        "category": file_metadata.get("category", "N/A"),
        "author": file_metadata.get("author", "N/A"),
        "status": file_metadata.get("status", random.choice(["trained", "untrained"])),
        "file_summary": file_metadata.get("file_summary", "N/A"),
        "uploaded_at": file_metadata.get("uploaded_at", datetime.now().isoformat()),
        "alfresco_path": file_metadata.get("alfresco_path", "N/A")
    }

def format_metadata_response(doc):
    """Properly formats the document with clean additionalAttributes"""
    response = {
        "_id": str(doc["_id"]),
        "node_id": doc["node_id"],
        "file_name": doc["file_name"],
        "file_type": doc["file_type"],
        "file_size": doc["file_size"],
        "category": doc.get("category", "N/A"),
        "author": doc.get("author", "N/A"),
        "status": doc.get("status", "untrained"),
        "file_summary": doc.get("file_summary"),
        "uploaded_at": doc["uploaded_at"],
        "alfresco_path": doc["alfresco_path"],
        "last_updated": doc.get("last_updated"),
        "additionalAttributes": {}
    }
    
    if isinstance(response["last_updated"], dict) and "$date" in response["last_updated"]:
        response["last_updated"] = response["last_updated"]["$date"]
    
    additional_attrs = {
        k: v for k, v in doc.items()
        if k not in STANDARD_FIELDS and not k.startswith("_")
    }
    
    if "additionalAttributes" in additional_attrs:
        nested_attrs = additional_attrs.pop("additionalAttributes")
        additional_attrs.update(nested_attrs)
    
    response["additionalAttributes"] = additional_attrs
    return response

# def extract_file_summary(file_path: str, mime_type: str) -> Optional[str]:
#     try:
#         nltk.data.find('tokenizers/punkt')
#     except LookupError:
#         logging.warning("NLTK punkt tokenizer missing - downloading...")
#         try:
#             nltk.download('punkt', quiet=True)
#         except Exception as e:
#             logging.error(f"Failed to download NLTK data: {str(e)}")
#             return None
    
#     try:
#         # --- Text Extraction ---
#         text = ""
        
#         # PDF files (first 20 pages max for performance)
#         if mime_type == "application/pdf":
#             try:
#                 import PyPDF2
#                 with open(file_path, "rb") as f:
#                     reader = PyPDF2.PdfReader(f)
#                     text = " ".join([
#                         page.extract_text() 
#                         for page in reader.pages[:20]  # Increased to 20 pages for larger docs
#                         if page.extract_text()
#                     ])
#             except Exception as e:
#                 logging.warning(f"PDF extraction error: {str(e)}")
#                 return None
        
#         # Word documents (full content)
#         elif mime_type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", 
#                           "application/msword"]:
#             try:
#                 import docx2txt
#                 text = docx2txt.process(file_path)
#             except Exception as e:
#                 logging.warning(f"DOCX extraction error: {str(e)}")
#                 return None
        
#         # Plain text files (first 100k chars)
#         elif mime_type.startswith("text/"):
#             try:
#                 with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
#                     text = f.read(100000)  # Increased to 100k characters for larger docs
#             except Exception as e:
#                 logging.warning(f"Text file read error: {str(e)}")
#                 return None
        
#         # --- Text Validation ---
#         text = text.strip()
#         if not text or len(text.split()) < 50:  # Increased minimum to 50 words
#             return None
            
#         # --- Dynamic Summary Length Calculation ---
#         word_count = len(text.split())
        
#         # 3 sentences per 100 words, with 50-sentence cap
#         sentences_count = min(
#             math.ceil(word_count / 100 * 3),  # 3 sentences per 100 words
#             50  # Absolute maximum
#         )
        
#         # --- Summarization ---
#         try:
#             parser = PlaintextParser.from_string(text, Tokenizer("english"))
#             summarizer = LsaSummarizer()
            
#             # Increased summary length parameters
#             summary = summarizer(
#                 parser.document, 
#                 sentences_count=sentences_count
#             )
#             return " ".join([str(sentence) for sentence in summary]).strip()
#         except Exception as e:
#             logging.warning(f"Sumy summarization error: {str(e)}")
#             return None
            
#     except Exception as e:
#         logging.error(f"Unexpected error in extract_file_summary: {str(e)}")
#         return None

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
        return None
    except Exception as e:
        logger.error(f"Error extracting file summary: {str(e)}")
        return None

__all__=[
    "logger",
    "ALFRESCO_URL",
    "DOWNLOAD_FOLDER",
    "AUTH",
    "ADMIN_AUTH",
    "PARENT_FOLDER_NODE_ID",
    "CMIS_URL",
    "MONGO_CLIENT",
    "STANDARD_FIELDS",
    "headers",
    "admin_headers",
    "create_folder_in_alfresco",
    "upload_file_to_alfresco",
    "fetch_file_from_alfresco",
    "delete_node",
    "get_file_metadata_from_db",
    "format_metadata_response",
    "extract_file_summary"
]