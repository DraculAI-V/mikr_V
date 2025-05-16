import logging
from fastapi import APIRouter, Depends, Response,status,HTTPException
from fastapi.responses import JSONResponse

from core.schema.schema import (
    UserQuestionRequest,
    UserRequest,
)
from core.user_question import getAnswers, module_questionByDate, user_question
from verify_main import verify_token
from datetime import date

router = APIRouter()

@router.post("/save_user_question")
async def post_question(data : UserQuestionRequest,user = Depends(verify_token)):
    try:
        user_details=user["user"]
        userid = user_details.get("id") 
        # print("user_id", userid)
        response = await user_question(data=data,userid=userid)
        # print(response)
        return response
    except Exception as e:
        logging.error(Exception, exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch User Questions")
    
@router.get("/module_questionByDate")
async def module_questionDate(profile:str, module:str, user = Depends(verify_token)):
    try:
        user_details=user["user"]
        userid = user_details.get("id") 
        # userid = user.get("id") 
        # print("user", userid)
        response = await module_questionByDate(profile=profile,module=module,user_id=userid)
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
    

@router.post("/module_answer")
#@rate_limiter(limit=3, seconds=1)
async def module_question(data:UserRequest,user = Depends(verify_token)):
    try:
        user_details=user["user"]
        userid = user_details.get("id") 
        # userid = user.get("id") 
        response = await getAnswers(data,userid)
        return response
    except HTTPException as ex:
        return JSONResponse(content={"message": ex.detail}, status_code=ex.status_code)
    except Exception as e:
        logging.error(Exception, exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch answer for module")