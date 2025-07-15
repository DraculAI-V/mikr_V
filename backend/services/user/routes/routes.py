
from typing import List
import logging
from beanie import PydanticObjectId
from fastapi import APIRouter, Body, Depends, Response,status,HTTPException
from fastapi.responses import JSONResponse

from core.model.models import ChatResponse, Modules
from core.schema.schema import (
    DeleteChatRequest,
    UserQuestionRequest,
    UserRequest,
)
from core.user_question import getAnswers, module_questionByDate, user_question, delete_user_question
from verify_main import verify_token
from datetime import date

router = APIRouter()

# @router.post("/save_user_question")
# async def post_question(data : UserQuestionRequest,user = Depends(verify_token)):
#     try:
#         user_details=user["user"]
#         userid = user_details.get("id") 
#         # print("user_id", userid)
#         response = await user_question(data=data,userid=userid)
#         # print(response)
#         return response
#     except Exception as e:
#         logging.error(Exception, exc_info=True)
#         raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch User Questions")

@router.post("/save_user_question")
async def post_question(data : UserQuestionRequest,user = Depends(verify_token)):
# async def post_question(data : UserQuestionRequest):
    try:
        user_details=user["user"]
        user_id = user_details.get("id") 
        # user_id = data.user_id
        # print("user_id", userid)
        response = await user_question(data=data,user_id=user_id)
        # print(response)
        return response
    except Exception as e:
        logging.error(Exception, exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch User Questions")
    
# @router.get("/module_questionByDate")
# async def module_questionDate(profile:str, module:str, user = Depends(verify_token)):
#     try:
#         user_details=user["user"]
#         userid = user_details.get("id") 
#         # userid = user.get("id") 
#         # print("user", userid)
#         response = await module_questionByDate(profile=profile,module=module,user_id=userid)
#         response = {
#             "questions" : response
#         }
#         return response
#     except HTTPException as e:
#         logging.error(str(e), exc_info=True)
#         raise HTTPException(status_code=e.status_code,detail=e.detail)
#     except Exception as e:
#         logging.error(str(e), exc_info=True)
#         raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch Question by date")
    
@router.get("/module_questionByDate")
async def module_questionDate(user = Depends(verify_token)):
    try:
        user_details=user["user"]
        userid = user_details.get("id") 
        # userid = user.get("id") 
        # print("user", userid)
        response = await module_questionByDate(user_id=userid)
        response = {
            "questions" : response
        }
        return response
    except HTTPException as e:
        logging.error(str(e), exc_info=True)
        raise HTTPException(status_code=e.status_code,detail=e.detail)
    except Exception as e:
        logging.error(str(e), exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch Question by date")
    


# @router.post("/module_answer")
# async def module_question(data:UserRequest,user = Depends(verify_token)):
#     try:
#         user_details=user["user"]
#         userid = user_details.get("id") 
#         # userid = user.get("id") 
#         response = await getAnswers(data,userid)
#         return response
#     except HTTPException as ex:
#         return JSONResponse(content={"message": ex.detail}, status_code=ex.status_code)
#     except Exception as e:                                                                                           
#         logging.error(Exception, exc_info=True)
#         raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch answer for module")
    

@router.post("/module_answer")
async def module_question(data:UserRequest,user = Depends(verify_token)):
# async def module_question(data:UserRequest):
    try:
        user_details=user["user"]
        userid = user_details.get("id") 
        # userid = data.user_id
        # userid = user.get("id") 
        response = await getAnswers(data,userid)
        return response
    except HTTPException as ex:
        return JSONResponse(content={"message": ex.detail}, status_code=ex.status_code)
    except Exception as e:
        logging.error(Exception, exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch answer for module")


@router.post("/start_session")
async def start_session(user=Depends(verify_token)):
    try:
        user_details=user["user"]
        userid = user_details.get("id") 

        # Create an empty session
        new_session = ChatResponse(
            user_id=PydanticObjectId(userid),
            date=[date.today()],
            chat_entries=[]  # No question yet
        )
        await new_session.insert()

        return {
            "message": "New session created successfully",
            "session_id": str(new_session.id)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create session: {str(e)}")
    


@router.get("/modules", response_model=List[str])
async def get_module_names(user=Depends(verify_token)):
    try:
        modules = await Modules.find_all().to_list()
        module_names = [mod.name for mod in modules]

        # Move "DOCUMENTS" to the front if it exists
        if "DOCUMENTS" in module_names:
            module_names.remove("DOCUMENTS")
            module_names.insert(0, "DOCUMENTS")

        return module_names
    except Exception as e:
        logging.error(f"Failed to fetch module names: {e}", exc_info=True)
        return []


@router.post("/delete_chat")
async def delete_chat(data: DeleteChatRequest, user=Depends(verify_token)
    ):

    try:
        # Call the delete_user_question function
        session_id=data.session_id
        response = await delete_user_question(session_id)
        return response

    except HTTPException as http_exc:
        # Raise HTTP exceptions as is
        raise http_exc
    except Exception as e:
        logging.error(
            f"Error in API for deleting chat response for question '{data.session_id}': {str(e)}",
            exc_info=True
        )
        # Raise an HTTP exception for any server errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal Server Error"
        )