import logging
from typing import Dict, List
from bson import ObjectId
from fastapi import HTTPException
from fastapi.responses import JSONResponse

from pydantic import BaseModel
from core.utils import (
    get_profileId_byName,
    get_moduleId_byName,
    make_hash,
    ishash_present
)
from fastapi import Depends,status
from core.schema.schema import (
    UserQuestionRequest,
    UserRequest,
)
from beanie import BeanieObjectId, PydanticObjectId
from beanie.operators import In
from core.model.models import ChatEntry, ChatResponse
from datetime import date,datetime, timedelta

# async def user_question(data: UserQuestionRequest,userid:str):
#     try:
#         profile_id = await get_profileId_byName(data.profile)
#         module_id = await get_moduleId_byName(
#                     profile=data.profile,
#                     modules=data.module
#                 )
        
#         qhash = make_hash(data.question)
#         ishash = await ishash_present(qhash,userid)
#         # print(ishash)

#         if not ishash:
#             chat = ChatResponse(
#                 profile_id=BeanieObjectId(profile_id),
#                 module_id=BeanieObjectId(module_id),
#                 user_id=BeanieObjectId(userid),
#                 question=data.question,
#                 q_hash=qhash,
#                 answer=data.answer,
#                 image=data.image,
#                 source=data.source,
#                 date=[datetime.now().date()],
#             )
#             await ChatResponse.insert(chat)
#             # print("image data", data.image)
#             # print("source data", data.source)
#             response = {
#                 "message": "Question Saved Successfully"
#             }
#         else:
#             response = {
#                 "message": "Same question already saved for today"
#             }

#         return response
#     except Exception as e:
#         return HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="Internal Server Error")

    
async def user_question(data: UserQuestionRequest, user_id: str):
    try:
        qhash = make_hash(data.question)

        is_duplicate = await ishash_present(qhash, user_id, data.session_id)

        if is_duplicate:
            return {"message": "Same question already saved for today"}
        print(data)

        parsed_source = {
            k: [e.dict() if hasattr(e, "dict") else e for e in v]
            for k, v in (data.source or {}).items()
        }

        # Create new ChatEntry
        new_entry = ChatEntry(
            question=data.question,
            q_hash=qhash,
            answer=data.answer,
            image=data.image,
            source=parsed_source
        )

        session_id = data.session_id

        # Try to find an existing ChatResponse
        chat_response = await ChatResponse.find_one(
            ChatResponse.id == ObjectId(session_id),
            ChatResponse.user_id == BeanieObjectId(user_id)
        )

        if chat_response:
            chat_response.chat_entries.append(new_entry)
            # chat_response.date.append(datetime.now().date())  # Optional: prevent duplicates
            chat_response.date = [datetime.now().date()]

            await chat_response.save()
        else:
            new_response = ChatResponse(
                user_id=BeanieObjectId(user_id),
                date=[datetime.now().date()],
                chat_entries=[new_entry]
            )
            await new_response.insert()

        return {"message": "Question Saved Successfully"}

    except Exception as e:
        print("Error:", str(e))
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="Internal Server Error")


# async def module_questionByDate(profile: str, module: str, user_id: str) -> Dict[str, List[str]]:
#     try:
#         profile_id = await get_profileId_byName(profile)
#         module_id = await get_moduleId_byName(profile=profile, modules=module)

#         today = date.today()
#         yesterday = today - timedelta(days=1)
#         last_7_days = [today - timedelta(days=i) for i in range(2, 8)]

#         chats = await ChatResponse.find(
#             ChatResponse.profile_id == BeanieObjectId(profile_id),
#             ChatResponse.module_id == BeanieObjectId(module_id),
#             ChatResponse.user_id == BeanieObjectId(user_id),
#             In(ChatResponse.date, [today, yesterday] + last_7_days)
#         ).to_list()  

#         output = {
#             "today": [],
#             "yesterday": [],
#             "last_7_days": []
#         }

#         for chat in chats:
#             if today in chat.date:
#                 output["today"].append(chat.question)
#             elif yesterday in chat.date:
#                 output["yesterday"].append(chat.question)
#             elif any(day in chat.date for day in last_7_days):
#                 output["last_7_days"].append(chat.question)

#         return output

#     except HTTPException as e:
#         raise HTTPException(status_code=e.status_code, detail=e.detail)
#     except Exception as e:
#         raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal Server Error")


# async def module_questionByDate(user_id: str) -> Dict[str, List[str]]:
#     try:
#         today = date.today()
#         yesterday = today - timedelta(days=1)
#         last_7_days = [today - timedelta(days=i) for i in range(2, 8)]

#         chats = await ChatResponse.find(
#             ChatResponse.user_id == BeanieObjectId(user_id),
#             In(ChatResponse.date, [today, yesterday] + last_7_days)
#         ).to_list()

#         if not chats:
#             return JSONResponse(
#                 status_code = 200,
#                 content = {"No chats found for the given user.":[]}
#             )

#         output = {
#             "today": [],
#             "yesterday": [],
#             "last_7_days": []
#         }
#         print(chats)
#         for chat in chats:
#             if chat.chat_entries:
#                 first_entry = chat.chat_entries[0]
#                 entry_data = {
#                     "session_id": str(chat.id),
#                     "question": first_entry.question
#                 }

#                 if chat.date == today:
#                     output["today"].append(entry_data)
#                 elif chat.date == yesterday:
#                     output["yesterday"].append(entry_data)
#                 elif chat.date in last_7_days:
#                     output["last_7_days"].append(entry_data)
#         print("output",output)
#         return output

#     except HTTPException as http_err:
#         raise http_err
#     except Exception as e:
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail="Internal Server Error"
#         )

async def module_questionByDate(user_id: str) -> Dict[str, List[str]]:
    try:
        today = date.today()
        yesterday = today - timedelta(days=1)
        last_7_days = [today - timedelta(days=i) for i in range(2, 8)]

        all_dates = [today, yesterday] + last_7_days

        chats = await ChatResponse.find(
            ChatResponse.user_id == BeanieObjectId(user_id),
            In(ChatResponse.date, all_dates)
        ).to_list()

        if not chats:
            return JSONResponse(
                status_code=200,
                content={"No chats found for the given user.": []}
            )

        output = {
            "today": [],
            "yesterday": [],
            "last_7_days": []
        }

        for chat in chats:
            if not chat.chat_entries or not chat.date:
                continue

            # extract the first (and only) date from the list
            chat_date = chat.date[0]  # Assuming date is a list with one date
            first_entry = chat.chat_entries[0]
            entry_data = {
                "session_id": str(chat.id),
                "question": first_entry.question
            }

            if chat_date == today:
                output["today"].append(entry_data)
            elif chat_date == yesterday:
                output["yesterday"].append(entry_data)
            elif chat_date in last_7_days:
                output["last_7_days"].append(entry_data)

        return output

    except HTTPException as http_err:
        raise http_err
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal Server Error"
        )
# async def getAnswers(data:UserRequest,userid):
#     try:
#         profile_id = await get_profileId_byName(data.profile)
#         module_id = await get_moduleId_byName(
#                     profile=data.profile,
#                     modules=data.module
#                 )

#         qhash = make_hash(data.question)
        
#         chat = await ChatResponse.find_one(
#             ChatResponse.user_id == BeanieObjectId(userid),
#             ChatResponse.profile_id == BeanieObjectId(profile_id),
#             ChatResponse.module_id == BeanieObjectId(module_id),
#             ChatResponse.q_hash == qhash
#         )
        
#         if not chat:
#             return None
#         return chat
#     except Exception as e:
#         raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="Internal Server Error")


async def getAnswers(data:UserRequest,userid):
    try:
        # profile_id = await get_profileId_byName(data.profile)
        # module_id = await get_moduleId_byName(
        #             profile=data.profile,
        #             modules=data.module
        #         )

        # qhash = make_hash(data.question)
        session_id = data.session_id

        chat = await ChatResponse.find_one(
            ChatResponse.user_id == BeanieObjectId(userid),
            ChatResponse.id == ObjectId(session_id)
        )
        
        if not chat:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No chat found for the given session ID and user ID"
            )
        
        if not chat.chat_entries:
            return JSONResponse(
                status_code = 200,
                content = {"chat_entries":[]}
            )
        
        if chat:
            return chat

        # Search for the matching q_hash in chat_entries
        # for entry in chat.chat_entries:
        #     if entry.q_hash == qhash:
                # return chat 
    
    # except Exception as e:
    #     raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="Internal Server Error")

    except HTTPException as http_err:
        raise http_err

    except Exception as e:
        print("Unexpected error in getAnswers:", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal Server Error"
        )
    
async def delete_user_question(session_id: str):
    try:
        # Convert to ObjectId
        try:
            session_oid = ObjectId(session_id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid session_id format")

        # Query by _id
        existing_chat = await ChatResponse.find_many({"_id": session_oid}).to_list()
        #print(f"Found chat: {existing_chat}")

        if not existing_chat:
            # Raise an HTTP exception if the chat response is not found
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat response not found"
            )

        # Delete the chat response
        for chat in existing_chat:
            await chat.delete()

        # Return a success response
        return {
            "message": "Chat response deleted successfully"
        }

    except HTTPException as http_exc:
        # Raise HTTP exceptions as is
        raise http_exc
    except Exception as e:
        logging.error(
            f"Error deleting chat response: {str(e)}",
            exc_info=True
        )
        # Raise an HTTP exception for any server errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal Server Error"
        )

    except Exception as e:
        logging.error(
            f"Error while deleting chat for session_id '{session_id}': {str(e)}",
            exc_info=True
        )
        # Raise an HTTP exception for any server errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal Server Error"
        )