from datetime import datetime
import logging
from beanie import BeanieObjectId
from bson import ObjectId
from fastapi.responses import JSONResponse
from fastapi import HTTPException
from core.model.models import (
    ChatResponse,
    Profiles,
    Modules
)
from beanie.operators import In
import hashlib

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

async def ishash_present(hash:str,userid):
    today_date = datetime.now().date()
    chat = await ChatResponse.find(
        ChatResponse.q_hash == hash,
        ChatResponse.user_id == BeanieObjectId(userid),
        ChatResponse.date == today_date
    ).to_list()

    if chat:
        return True
    else:
        return False


# async def ishash_present(q_hash: str, user_id, session_id: str) -> bool:
#     today_date = datetime.now().date()
#     chat_response = await ChatResponse.find_one(
#         ChatResponse.id == ObjectId(session_id),
#         ChatResponse.user_id == BeanieObjectId(user_id)
#     )

#     if not chat_response:
#         return False
        
#     for entry in chat_response.chat_entries:
#         if entry.q_hash == q_hash and today_date in chat_response.date:
#             return True

#     return False




