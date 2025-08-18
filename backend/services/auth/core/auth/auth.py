import json
import httpx
from pydantic import EmailStr
import logging
from pymongo.encryption import Algorithm
from typing import Tuple
from fastapi import APIRouter, Body, Depends,Request,status,HTTPException
from fastapi.responses import JSONResponse
from beanie import BeanieObjectId,exceptions
from fastapi_users import models,exceptions
from fastapi_users.authentication import AuthenticationBackend, Strategy
from fastapi_users.manager import BaseUserManager, UserManagerDependency
from fastapi_users.openapi import OpenAPIResponseType
from fastapi_users.router.common import ErrorCode, ErrorModel
from fastapi_users import schemas
from fastapi_users import FastAPIUsers
from beanie import BeanieObjectId

from core.auth.bearer import MyBearerTransport
from core.schema.schemas import UserResponse, Credentials
from config import auth_settings
from core.user.userManager import get_user_manager
from core.dependencies import get_database_strategy, get_refresh_database_strategy
from core.model.models import AccessToken, RefreshToken, User,Role
from core.auth.backend import AuthBackend 
from verify_main import verify_token

LOGGING_URL = "http://logging:8800/api/logging/auth_logs"

logger = logging.getLogger(__name__)

bearerTransport = MyBearerTransport(tokenUrl="/api/auth/login")

auth_backend = AuthBackend(
    name="database",
    transport=bearerTransport,
    get_strategy=get_database_strategy,
    get_refresh_strategy=get_refresh_database_strategy
)


fastapi_users = FastAPIUsers[User, BeanieObjectId](
    get_user_manager,
    [auth_backend],
)

user = fastapi_users.current_user(optional=True)
current_user = fastapi_users.current_user(active=True)
current_superuser = fastapi_users.current_user(active=True,superuser=True)

 
router = APIRouter()

@router.get("/num_visited")
async def number_visitor():
    try:
        all_user = await User.find_all().to_list()
        visitor = sum(user.visited for user in all_user)
        return {"total_visited": visitor}
    except Exception as e:
        logging.error(str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get number of users logged in"
        )

@router.get("/num_loggedin")
async def number_active_user():
    try:
        tokens = await AccessToken.find_all().to_list()
        print(tokens)
        return {"loggin_users": len(tokens)}
    except Exception as e:
        logging.error(str(e), exc_info=True)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to get number of users loggedin")


# @router.get("/num_loggedin")
# async def number_active_user():
#     try:
#         active_users = await User.find(User.is_active == True).count()
#         return {"logged_in_users": active_users}
#     except Exception as e:
#         logging.error(str(e), exc_info=True)
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
#             detail="Failed to get number of users logged in"
#         )

# @router.get(
#     "/m",
#     response_model=UserResponse,
#     responses={
#         status.HTTP_401_UNAUTHORIZED: {
#             "description": "Missing token or inactive user.",
#         },
#     },
# )

# async def me(
#     user: User = Depends(current_user)
# ):
#     try:
#         _user = UserResponse(
#             id=user.id,
#             email=user.email,
#             is_active=user.is_active,
#             is_superuser=user.is_superuser,
#             is_verified=user.is_verified,
#         )

#         return schemas.model_validate(UserResponse, _user)
#     except Exception as e:
#         raise HTTPException(detail="Error while getting user details",status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)





def get_auth_router(
    backend: AuthBackend,
    get_user_manager: UserManagerDependency[models.UP, models.ID],
    requires_verification: bool = False,
) -> APIRouter:
    """Generate a router with login/logout routes for an authentication backend."""
    router = APIRouter()
    # get_user_manager = fastapi_users.get_user_manager,
    # authenticator: Authenticator,
    authenticator = fastapi_users.authenticator
    get_current_user_token = authenticator.current_user_token(
        active=True, verified=requires_verification
    )

    login_responses: OpenAPIResponseType = {
        status.HTTP_400_BAD_REQUEST: {
            "model": ErrorModel,
            "content": {
                "application/json": {
                    "examples": {
                        ErrorCode.LOGIN_BAD_CREDENTIALS: {
                            "summary": "Bad credentials or the user is inactive.",
                            "value": {"detail": ErrorCode.LOGIN_BAD_CREDENTIALS},
                        },
                        ErrorCode.LOGIN_USER_NOT_VERIFIED: {
                            "summary": "The user is not verified.",
                            "value": {"detail": ErrorCode.LOGIN_USER_NOT_VERIFIED},
                        },
                    }
                }
            },
        },
        **backend.transport.get_openapi_login_responses_success(),
    }

    @router.post(
        "/login",
        name=f"auth:{backend.name}.login",
        responses=login_responses,
    )

    async def login(
        request: Request,
        credentials: Credentials,
        user_manager: BaseUserManager[User,BeanieObjectId] = Depends(get_user_manager),
        strategy: Strategy[User,BeanieObjectId] = Depends(backend.get_strategy),
        refresh_strategy: Strategy[User,BeanieObjectId] = Depends(backend.get_refresh_strategy),
    ):

        _user = None
        user = None
        try:
            _user = await user_manager.get_by_email(credentials.username)
        except Exception as e:
            logging.error(str(e))

        try:
            user = await user_manager.authenticate(credentials)

            if user:
                user.visited += 1
                user.is_active = True
                try:
                    await user.replace()
                except (ValueError, exceptions.DocumentNotFound):
                    logging.error("Can't replace a non-existing document in user")

        except exceptions.UserNotExists:
            user = None
            logging.error("Login failed",exc_info=True)

        if user is None or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ErrorCode.LOGIN_BAD_CREDENTIALS,
            )
        if requires_verification and not user.is_verified:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ErrorCode.LOGIN_USER_NOT_VERIFIED,
            )

        response = await backend.login(strategy,refresh_strategy, user)
        print(response)
        response_body = response.body.decode("utf-8") 
        token_data = json.loads(response_body)
        
        access_token = token_data.get("access_token")

        print(access_token)

        header = {
            "Authorization": f"Bearer {access_token}"  # Sending the token in the Authorization header
        }

        print("login header", header)

        try:
            async with httpx.AsyncClient() as client:
                log_data = {
                    "action": "login"
                }
                await client.post(LOGGING_URL, params=log_data, headers=header) 
        except Exception as log_error:
            logging.error(f"Error logging user action: {log_error}")

        await user_manager.on_after_login(user, request, response)
        return response
       
    

    
    logout_responses: OpenAPIResponseType = {
        **{
            status.HTTP_401_UNAUTHORIZED: {
                "description": "Missing token or inactive user."
            }
        },
        **backend.transport.get_openapi_logout_responses_success(),
     }

    @router.post(
        "/refresh",
        name=f"auth:{backend.name}.refresh",
    )
    async def refresh_access_token(
        request: Request,
        refresh_token: str = Body(..., embed=True),
        user_manager: BaseUserManager[User, BeanieObjectId] = Depends(get_user_manager),
        refresh_strategy: Strategy[User, BeanieObjectId] = Depends(backend.get_refresh_strategy),
        strategy: Strategy[User, BeanieObjectId] = Depends(backend.get_strategy),
    ):
    
        user = await refresh_strategy.read_token(refresh_token, user_manager)

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token.",
            )

        new_access_token = await backend.refresh(strategy, user)
        return new_access_token
    
    verify_responses: OpenAPIResponseType = {
        status.HTTP_400_BAD_REQUEST: {
            "model": ErrorModel,
            "content": {
                "application/json": {
                    "examples": {
                        ErrorCode.LOGIN_BAD_CREDENTIALS: {
                            "summary": "Bad credentials or the user is inactive.",
                            "value": {"detail": ErrorCode.LOGIN_BAD_CREDENTIALS},
                        },
                        ErrorCode.LOGIN_USER_NOT_VERIFIED: {
                            "summary": "The user is not verified.",
                            "value": {"detail": ErrorCode.LOGIN_USER_NOT_VERIFIED},
                        },
                    }
                }
            },
        },
        **backend.transport.get_openapi_login_responses_success(),
    }
    
    @router.post(
            "/verify", name=f"auth:{backend.name}.verify"
    )
    async def verify(
        user = Depends(current_user),
        # user_manager: BaseUserManager[User,BeanieObjectId] = Depends(get_user_manager)
    ):
        print("verify api")
        try:

            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={"message": "User authenticated","user":await user.to_serializable_dict()},
            )

        except Exception as e:
            print(str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error during authentication" + str(e)
            )



    # @router.post(
    #     "/logout", name=f"auth:{backend.name}.logout", responses=logout_responses
    # )
    # async def logout(
    #     request: Request,
    #     user_token: Tuple[User, str] = Depends(get_current_user_token),
    #     strategy: Strategy[User,BeanieObjectId] = Depends(backend.get_strategy),
    #     refresh_strategy: Strategy[User,BeanieObjectId] = Depends(backend.get_refresh_strategy),
    # ):
    #     try:
    #         user, token = user_token
    #         print("user details", user)
    #         print("user token", token)

    #         refresh_token_doc = await RefreshToken.find_one(RefreshToken.user_id == user.id)
    #         refresh_token = refresh_token_doc.token if refresh_token_doc else None
    
    #         await backend.logout(strategy, refresh_strategy, user, refresh_token)  

    #         user.is_active = False
    #         await user.replace()
            
            
    #         return {"message": "Logged out successfully"}
    #     except Exception as e:
    #         raise HTTPException(
    #             status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    #             detail="Error during logout " + str(e)
    #         )
    # return router

    @router.post(
        "/logout", name=f"auth:{backend.name}.logout", responses=logout_responses
    )
    async def logout(
        request: Request,
        user_token = Depends(verify_token),
        strategy: Strategy[User,BeanieObjectId] = Depends(backend.get_strategy),
        refresh_strategy: Strategy[User,BeanieObjectId] = Depends(backend.get_refresh_strategy),
    ): 
        try:
            user_data = user_token["user"]
            access_token = user_token["access_token"]
            print("user details", user_data)
            print("user token", access_token )

            user = await User.get(user_data["id"])
            if not user:
                raise HTTPException(status_code=404, detail="User not found")

            refresh_token_doc = await RefreshToken.find_one(RefreshToken.user_id == user.id)
            refresh_token = refresh_token_doc.token if refresh_token_doc else None

            header = {
            "Authorization": f"Bearer {access_token}"
            }

            print("logout header", header)

            try:
                async with httpx.AsyncClient() as client:
                    log_data = {
                        "action": "logout"
                    }
                    await client.get(LOGGING_URL, params=log_data, headers=header) 
            except Exception as log_error:
                logging.error(f"Error logging user action: {log_error}")
    
            await backend.logout(strategy, refresh_strategy, user, refresh_token)  

            user.is_active = False
            await user.replace()
            
            return {"message": "Logged out successfully"}
        
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error during logout " + str(e)
            )
    return router



RESET_PASSWORD_RESPONSES: OpenAPIResponseType = {
    status.HTTP_400_BAD_REQUEST: {
        "model": ErrorModel,
        "content": {
            "application/json": {
                "examples": {
                    ErrorCode.RESET_PASSWORD_BAD_TOKEN: {
                        "summary": "Bad or expired token.",
                        "value": {"detail": ErrorCode.RESET_PASSWORD_BAD_TOKEN},
                    },
                    ErrorCode.RESET_PASSWORD_INVALID_PASSWORD: {
                        "summary": "Password validation failed.",
                        "value": {
                            "detail": {
                                "code": ErrorCode.RESET_PASSWORD_INVALID_PASSWORD,
                                "reason": "Password should be at least 3 characters",
                            }
                        },
                    },
                }
            }
        },
    },
}



def get_reset_password_router(
    get_user_manager: UserManagerDependency[models.UP, models.ID],
) -> APIRouter:
    """Generate a router with the reset password routes."""
    router = APIRouter()

    @router.post(
        "/forgot-password",
        status_code=status.HTTP_202_ACCEPTED,
        name="reset:forgot_password",
    )
    async def forgot_password(
        request: Request,
        email: str = Body(..., embed=True),
        security_question: str = Body(..., embed=True),
        security_answer: str = Body(..., embed=True),
        user_manager: BaseUserManager[models.UP, models.ID] = Depends(get_user_manager),
    ):
        try:
            user = await user_manager.get_by_email(email)
            # print("user details", user)
        except exceptions.UserNotExists:
            return None
        
        if user.security_question != security_question:
            raise HTTPException(status_code=400, detail="Invalid security question")
        
        if user.security_answer.lower() != security_answer.lower():
            raise HTTPException(status_code=400, detail="Incorrect security answer")

        try:
            reset_token = await user_manager.forgot_password(user, request)
        except exceptions.UserInactive:
            raise HTTPException(status_code=400, detail="User is inactive")
        return {"reset_token" : reset_token}

    @router.post(
        "/reset-password",
        name="reset:reset_password",
        responses=RESET_PASSWORD_RESPONSES,
    )
    async def reset_password(
        request: Request,
        token: str = Body(...),
        password: str = Body(...),
        user_manager: BaseUserManager[models.UP, models.ID] = Depends(get_user_manager),
    ):
        try:
            await user_manager.reset_password(token, password, request)
            return {"message": "Password reset successful"}
        except (
            exceptions.InvalidResetPasswordToken,
            exceptions.UserNotExists,
            exceptions.UserInactive,
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ErrorCode.RESET_PASSWORD_BAD_TOKEN,
            )
        except exceptions.InvalidPasswordException as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": ErrorCode.RESET_PASSWORD_INVALID_PASSWORD,
                    "reason": e.reason,
                },
            )

    return router




reset_password_router = get_reset_password_router(get_user_manager=fastapi_users.get_user_manager)      


auth_router = get_auth_router(auth_backend,get_user_manager=fastapi_users.get_user_manager)
router.include_router(auth_router)
router.include_router(reset_password_router)
