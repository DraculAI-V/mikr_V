from fastapi import APIRouter,status
from fastapi.responses import RedirectResponse, JSONResponse
from core.user.user import (
    create_user
    )
import httpx

AUTH_VERIFY_URL = "http://auth:8500/api/auth/verify"
TOKENS_URL = "http://"
FRONTEND_URL = "http://"

router = APIRouter()


@router.post("/callback")
async def callback(authcode: str):
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                TOKENS_URL,
                data={
                    "code": authcode
                },
        ) 

        response = response.json()
        access_token = response.get("access_token")
        refresh_token = response.get("refresh_token")

    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"Error Occured": str(e)})
    
    response = RedirectResponse(url = FRONTEND_URL)
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        samesite="Strict"
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        samesite="Strict"
    )

    return response
        

router.include_router(create_user,tags=["User Create"]) 