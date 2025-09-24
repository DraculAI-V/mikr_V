from ast import In, Set
from beanie.operators import Set, In
import logging
import os
from core.utils import get_modules_profileDB, get_modules_profileDIR, get_modulesId_byName, get_profileId_byName, get_profileName_inDB, get_profilesName_inDIR
from model.models import *
from config.config import file_settings

# async def initialize():
#     try:
#         # Check if profile already exists to prevent duplication
#         if await Profiles.count() > 0:
#             logging.info("Profiles already exist, skipping hardcoded insert.")
#             return

#         # Create the Profile first
#         profile = Profiles(name="literature", modules_id=[])
#         await profile.insert()

#         # Create Modules with profile_id assigned
#         module1 = Modules(name="DOCUMENTS", profile_id=profile.id)
#         module2 = Modules(name="Country Dossiers", profile_id=profile.id)
#         module3 = Modules(name="MoU", profile_id=profile.id)
#         module4 = Modules(name="References", profile_id=profile.id)
#         module5 = Modules(name="API", profile_id=profile.id)

#         # Insert all modules
#         await module1.insert()
#         await module2.insert()
#         await module3.insert()
#         await module4.insert()
#         await module5.insert()

#         # Update the profile with the module IDs
#         profile.modules_id = [module1.id, module2.id, module3.id, module4.id, module5.id]
#         await profile.save()

#         logging.info("profile and modules added successfully.")
    
#     except Exception as e:
#         logging.error(f"Error adding data: {e}", exc_info=True)
#     print("Database connected:", setting.mongo_db) 


async def initialize():
    try:
        if not os.path.exists(file_settings.pdfs_path) or not os.path.isdir(file_settings.pdfs_path):
            raise Exception("PDFs folder must exist and be a directory")

        profilesDIR = get_profilesName_inDIR()
        profilesDB = await get_profileName_inDB()

        # Remove profiles that no longer exist in filesystem
        profiles_to_delete = profilesDB - profilesDIR
        # profiles_to_delete = (profilesDB or set()) - (profilesDIR or set())
        if profiles_to_delete:
            await delete_profilesDB(profiles_to_delete)

        # Sync each profile
        for profile in profilesDIR:
            await insert_or_update_profile(profile)

        logging.info("Initialization complete.")

    except Exception as e:
        logging.error(f"Error during initialization: {str(e)}", exc_info=True)


async def insert_or_update_profile(profile_name: str):
    try:
        # Create or update profile entry
        await Profiles.find_one(Profiles.name == profile_name).upsert(
            Set({"name": profile_name}),
            on_insert=Profiles(name=profile_name, modules_id=[])
        )

        profile_id = await get_profileId_byName(profile_name)
        modulesDIR = get_modules_profileDIR(profile_name)
        modulesDB = await get_modules_profileDB(profile_name)

        flag = True

        # Remove ALL_DOCUMENTS from DB list temporarily
        if "DOCUMENTS" in modulesDB:
            flag = False
            modulesDB.remove("DOCUMENTS")

        # Detect changes
        newModulesDIR = modulesDIR - modulesDB
        removedModulesDB = modulesDB - modulesDIR

        # Delete removed modules from DB
        if removedModulesDB:
            await Modules.find(
                In(Modules.name, list(removedModulesDB)),
                Modules.profile_id == profile_id
            ).delete()
            logging.info(f"Removed modules for profile '{profile_name}': {removedModulesDB}")

        # Add ALL_DOCUMENTS logic
        modulesDIR.add("DOCUMENTS")
        if flag:
            newModulesDIR.add("DOCUMENTS")

        # Insert new modules
        if newModulesDIR:
            new_module_docs = [Modules(name=mod, profile_id=profile_id) for mod in newModulesDIR]
            await Modules.insert_many(new_module_docs)
            logging.info(f"Inserted modules for profile '{profile_name}': {newModulesDIR}")

        final_modules_list = ["DOCUMENTS"] + sorted(
            [mod for mod in modulesDIR if mod != "DOCUMENTS"]
        )

        # Update profile with latest module IDs
        module_ids = await get_modulesId_byName(final_modules_list, profile_name)
        await Profiles.find_one(Profiles.name == profile_name).update(
            Set({Profiles.modules_id: module_ids})
        )

    except Exception as e:
        logging.error(f"Error while inserting/updating profile '{profile_name}': {str(e)}", exc_info=True)


async def delete_profilesDB(profiles):
    for profile in profiles:
        modules = await get_modules_profileDB(profile)
        await delete_profile_and_modules(profile, modules)


async def delete_profile_and_modules(profile_name, modules):
    try:
        profile = await Profiles.find_one(Profiles.name == profile_name)
        if not profile:
            return

        profile_id = profile.id
        # Delete all modules for the profile
        await Modules.find(
            In(Modules.name, modules),
            Modules.profile_id == profile_id
        ).delete()

        # Delete the profile itself
        await profile.delete()

        logging.info(f"Deleted profile '{profile_name}' and its modules")

    except Exception as e:
        logging.error(f"Error while deleting profile/modules for '{profile_name}': {str(e)}", exc_info=True)