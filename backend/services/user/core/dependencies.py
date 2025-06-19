from ast import In, Set
import logging
import os
from core.model.models import *
from config import setting

async def initialize():
    try:
        # Check if profile already exists to prevent duplication
        if await Profiles.count() > 0:
            logging.info("Profiles already exist, skipping hardcoded insert.")
            return

        # Create the Profile first
        profile = Profiles(name="literature", modules_id=[])
        await profile.insert()

        # Create Modules with profile_id assigned
        module1 = Modules(name="DOCUMENTS", profile_id=profile.id)
        module2 = Modules(name="Country Dossiers", profile_id=profile.id)
        module3 = Modules(name="MoU", profile_id=profile.id)
        module4 = Modules(name="References", profile_id=profile.id)
        module5 = Modules(name="API", profile_id=profile.id)

        # Insert all modules
        await module1.insert()
        await module2.insert()
        await module3.insert()
        await module4.insert()
        await module5.insert()

        # Update the profile with the module IDs
        profile.modules_id = [module1.id, module2.id, module3.id, module4.id, module5.id]
        await profile.save()

        logging.info("profile and modules added successfully.")
    
    except Exception as e:
        logging.error(f"Error adding data: {e}", exc_info=True)
    print("Database connected:", setting.mongo_db) 

