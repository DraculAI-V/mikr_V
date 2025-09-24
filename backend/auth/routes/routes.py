from fastapi import APIRouter,status,Depends
from fastapi.responses import RedirectResponse, JSONResponse
from core.user.user import (
    create_user
    )
import httpx
from config.config import url_settings
from core.user.userManager import get_user_manager, UserManager
from core.auth.auth import auth_backend
from core.schema.schemas import UserCreate
from core.model.models import Role, AccessToken,RefreshToken
from fastapi_users.authentication import Strategy
from core.model.models import SMUser
from beanie import BeanieObjectId

router = APIRouter()


@router.post("/callback")
async def callback(
    authcode: str,
    user_manager: UserManager = Depends(get_user_manager),
    # strategy: Strategy[User, BeanieObjectId] = Depends(auth_backend.get_strategy),
    # refresh_strategy: Strategy[User, BeanieObjectId] = Depends(auth_backend.get_refresh_strategy),
):
    try:
        # Step 1: Exchange auth code for tokens
        async with httpx.AsyncClient() as client:
            token_res = await client.post(
                url=url_settings.SM_GET_TOKENS_URL,
                json={"authcode": authcode}
            )
        token_res.raise_for_status()
        tokens = token_res.json()
        access_token = tokens.get("access_token")
        refresh_token = tokens.get("refresh_token")


        if not access_token or not refresh_token:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"error": "Token response missing access/refresh token"},
            )

        # Step 2: Verify token & get user details
        async with httpx.AsyncClient() as client:
            verify_res = await client.get(
                url=url_settings.SM_VERIFY_TOKEN_URL,
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=10
            )
        verify_res.raise_for_status()
        user_details = verify_res.json()

        user_id = user_details.get("userId")
        if not user_id:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"error": "User verification failed, no userId"},
            )

        role_name = user_details.get("roleName")
        # Step 3: Ensure user exists in DB

        role = await Role.find_one(Role.name == role_name)
        if not role:
            role = Role(name=role_name, permissions=[])  # set default permissions as needed
            await role.insert()
        
        print(user_id)
        user = await SMUser.find_one(SMUser.email == str(user_id))
        if not user:
            user = SMUser(
                email=str(user_id),
                role_id=str(role.id)
            )
            await user.insert()
        print(role_name)

        # Step 4: Issue app tokens via FastAPI Users
        access_token_dict = AccessToken(
            token=access_token,
            user_id=BeanieObjectId(user.id)
        )
        refresh_token_dict = RefreshToken(
            token=refresh_token,
            user_id=BeanieObjectId(user.id)
        )
        await access_token_dict.create()
        await refresh_token_dict.create()

        # Step 5: Redirect to frontend with cookies
        response = RedirectResponse(url=url_settings.MIKR_FRONTEND_URL,status_code=303)
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            samesite=None,
            secure=True,
        )
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            samesite=None,
            secure=True,
        )
        return response

    except httpx.HTTPStatusError as e:
        return JSONResponse(
            status_code=e.response.status_code,
            content={"error": f"Upstream error: {e.response.text}"},
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": str(e)},
        )
        

router.include_router(create_user,tags=["User Create"]) 