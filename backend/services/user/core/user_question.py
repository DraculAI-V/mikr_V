import logging
from typing import Dict, List
from fastapi import HTTPException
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
from beanie import BeanieObjectId
from beanie.operators import In
from core.model.models import ChatResponse
from datetime import date,datetime, timedelta

async def user_question(data: UserQuestionRequest,userid:str):
    try:
        profile_id = await get_profileId_byName(data.profile)
        module_id = await get_moduleId_byName(
                    profile=data.profile,
                    modules=data.module
                )
        
        qhash = make_hash(data.question)
        ishash = await ishash_present(qhash,userid)
        # print(ishash)

        if not ishash:
            chat = ChatResponse(
                profile_id=BeanieObjectId(profile_id),
                module_id=BeanieObjectId(module_id),
                user_id=BeanieObjectId(userid),
                question=data.question,
                q_hash=qhash,
                answer=data.answer,
                image=data.image,
                source=data.source,
                date=[datetime.now().date()],
            )
            await ChatResponse.insert(chat)
            print("image data", data.image)
            print("source data", data.source)
            response = {
                "message": "Question Saved Successfully"
            }
        else:
            response = {
                "message": "Same question already saved for today"
            }
        # else:
        #     existing_chat = await ChatResponse.find_one(
        #         {
        #             "profile_id": BeanieObjectId(profile_id),
        #             "module_id": BeanieObjectId(module_id),
        #             "user_id": BeanieObjectId(userid),
        #             "q_hash": qhash
        #         }
        #     )

        #     if existing_chat:
        #         # Check if today's date is already in the date list
        #         today_date = datetime.now().date()
        #         if today_date not in existing_chat.date:
        #             # Update ChatResponse to include today's date
        #             existing_chat.date.append(today_date)
        #             await existing_chat.save()
        #             response = {
        #                 "message": "ChatResponse updated with today's date"
        #             }
        #         else:
        #             response = {
        #                 "message": "Today's date already present in ChatResponse"
        #             }
        #     else:
        #         response = {
        #             "message": "Question Already Present"
        #         }
        return response
    except Exception as e:
        return HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="Internal Server Error")
    


async def module_questionByDate(profile: str, module: str, user_id: str) -> Dict[str, List[str]]:
    try:
        profile_id = await get_profileId_byName(profile)
        module_id = await get_moduleId_byName(profile=profile, modules=module)

        today = date.today()
        yesterday = today - timedelta(days=1)
        last_7_days = [today - timedelta(days=i) for i in range(2, 8)]

        chats = await ChatResponse.find(
            ChatResponse.profile_id == BeanieObjectId(profile_id),
            ChatResponse.module_id == BeanieObjectId(module_id),
            ChatResponse.user_id == BeanieObjectId(user_id),
            In(ChatResponse.date, [today, yesterday] + last_7_days)
        ).to_list()  

        output = {
            "today": [],
            "yesterday": [],
            "last_7_days": []
        }

        for chat in chats:
            if today in chat.date:
                output["today"].append(chat.question)
            elif yesterday in chat.date:
                output["yesterday"].append(chat.question)
            elif any(day in chat.date for day in last_7_days):
                output["last_7_days"].append(chat.question)

        return output

    except HTTPException as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Internal Server Error")


async def getAnswers(data:UserRequest,userid):
    try:
        profile_id = await get_profileId_byName(data.profile)
        module_id = await get_moduleId_byName(
                    profile=data.profile,
                    modules=data.module
                )

        qhash = make_hash(data.question)
        
        chat = await ChatResponse.find_one(
            ChatResponse.user_id == BeanieObjectId(userid),
            ChatResponse.profile_id == BeanieObjectId(profile_id),
            ChatResponse.module_id == BeanieObjectId(module_id),
            ChatResponse.q_hash == qhash
        )
        
        if not chat:
            return None
        return chat
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail="Internal Server Error")