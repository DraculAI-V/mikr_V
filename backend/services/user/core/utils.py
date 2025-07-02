from ast import List
from typing import List
from datetime import datetime
import logging
import os
from beanie import BeanieObjectId
from bson import ObjectId
from fastapi.responses import JSONResponse
from fastapi import HTTPException
from pydantic import BaseModel
from core.model.models import (
    ChatResponse,
    Profiles,
    Modules
)
from config import setting, file_settings
from beanie.operators import In
import hashlib

def get_profilesName_inDIR():
    return set(profile for profile in os.listdir(file_settings.pdfs_path) 
                if os.path.isdir(os.path.join(file_settings.pdfs_path,profile)))

async def get_profileName_inDB():
    class ProfileName(BaseModel):
        name: str
    try:
        profilesDB = await Profiles.find_all().project(ProfileName).to_list()
        return set(i.name for i in  profilesDB)
    except Exception as e:
        logging.error(f"Error while getting profile name from DB {str(e)}",exc_info=True)

def get_modules_profileDIR(profile:str):
    try:
        path = os.path.join(file_settings.pdfs_path,profile)
        modules = os.listdir(path)
        return set(module for module in modules if os.path.isdir(os.path.join(path,module)))
    except Exception as e:
        logging.error(f"Error while getting modules for a profile in DIR {str(e)}",exc_info=True) 

async def get_modules_profileDB(profile):
    try:
        profiles = await Profiles.find(In(Profiles.name,[profile])).to_list()
        result = set(id for _profile in profiles for id in _profile.modules_id)
        return await get_module_names_by_ids(result)
    except Exception as e:
        logging.error(f"Error happened while fetching module for profiles in DB {str(e)}",exc_info=True)

async def get_module_names_by_ids(module_id: List[BeanieObjectId]) -> List[str]:
    class ModuleId(BaseModel):
        _id:BeanieObjectId
        name:str
    try:
        modules = await Modules.find(In(Modules.id,module_id)).project(ModuleId).to_list()
        module_ids = [module.name for module in modules]
        return set(module_ids)
    except Exception as e:
        logging.error(f"Error happened while fetching name for modules by its ids {str(e)}",exc_info=True)




async def get_profileId_byName(profile:str):
    _profile = await Profiles.find_one(Profiles.name == profile)
    if _profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return _profile.id


async def get_modulesId_byName(modules,profile):
    profile_id = await get_profileId_byName(profile)
    _modules = await Modules.find(In(Modules.name,modules),Modules.profile_id == profile_id).to_list()
    if not _modules:
        raise HTTPException(status_code=404, detail="Modules not found")
    return [_.id for _ in _modules ]

async def get_moduleId_byName(modules,profile):
    profile_id = await get_profileId_byName(profile)
    _modules = await Modules.find_one(Modules.name == modules,Modules.profile_id == profile_id)
    if _modules is None:
        raise HTTPException(status_code=404, detail="Module not found")
    return _modules.id

async def getProfileNameById(ids):
    profiles = await Profiles.find(In(Profiles.id,ids)).to_list()
    if not profiles:
        raise HTTPException(status_code=404, detail="Profiles not found")
    return [profile.name for profile in profiles]

async def getModulesNameByProfile(name):
    profileId = await get_profileId_byName(name)
    modules = await Modules.find(Modules.profile_id == profileId).to_list()
    if modules is None:
        raise HTTPException(status_code=404, detail="Modules not found")
    return [module.name for module in modules]

async def get_module_name_by_id(module_id):
    module = await Modules.find_one({"_id": module_id})
    print(module)
    return module.name

def make_hash(term:str):
    hash = hashlib.sha256()
    temp = bytes((term.lower()),'utf-8')
    hash.update(temp)
    return hash.hexdigest()

# async def ishash_present(hash:str,userid):
#     today_date = datetime.now().date()
#     chat = await ChatResponse.find(
#         ChatResponse.q_hash == hash,
#         ChatResponse.user_id == BeanieObjectId(userid),
#         ChatResponse.date == today_date
#     ).to_list()

#     if chat:
#         return True
#     else:
#         return False


async def ishash_present(q_hash: str, user_id, session_id: str) -> bool:
    today_date = datetime.now().date()
    chat_response = await ChatResponse.find_one(
        ChatResponse.id == ObjectId(session_id),
        ChatResponse.user_id == BeanieObjectId(user_id)
    )

    if not chat_response:
        return False
        
    for entry in chat_response.chat_entries:
        if entry.q_hash == q_hash and today_date in chat_response.date:
            return True

    return False




