import logging
import re
from typing import Any, Dict, Optional
from beanie import BeanieObjectId
from fastapi import Depends, Request, Response
import fastapi_users
from fastapi_users_db_beanie import ObjectIDIDMixin
from fastapi_users import BaseUserManager
from fastapi_users import exceptions, models
from fastapi_users.jwt import generate_jwt
from fastapi import Depends, HTTPException, Request

from config.config import auth_settings
from core.schema.schemas import UserCreate
from core.dependencies import get_user_db
from core.model.models import Role, User


logger = logging.getLogger(__name__)

async def get_user_manager(user_db = Depends(get_user_db)):
    yield UserManager(user_db=user_db)

class UserManager(ObjectIDIDMixin,BaseUserManager[User,BeanieObjectId]):
    reset_password_token_secret = auth_settings.SECRET

    async def on_after_register(self, user: User, request: Optional[Request] = None):
        print(f"User {user.id} has registered.")
        logging.info(f"User {user.id} has registered.")

    async def on_after_login(
        self,
        user: User,
        request: Optional[Request] = None,
        response: Optional[Response] = None,
    ):
        print(f"User {user.id} logged in.")
        logging.info(f"User {user.id} logged in.")

    async def on_after_update(
        self,
        user: User,
        update_dict: Dict[str, Any],
        request: Optional[Request] = None,
    ):
        print(f"User {user.id} has been updated with {update_dict}.")
        logging.info(f"User {user.id} has been updated with {update_dict}.")

    async def on_after_forgot_password(
        self, user: User, token: str, request: Optional[Request] = None
    ):
        # print(f"User {user.id} has forgot their password. Reset token: {token}")
        logging.info(f"User {user.id} has forgot their password. Reset token: {token}")
        return ("password reset successfull")

    async def on_after_request_verify(
        self, user: User, token: str, request: Optional[Request] = None
    ):
        print(f"Verification requested for user {user.id}. Verification token: {token}")
        logging.info(f"Verification requested for user {user.id}. Verification token: {token}")

    async def on_after_verify(
        self, user: User, request: Optional[Request] = None
    ):
        print(f"User {user.id} has been verified")
        logging.info(f"User {user.id} has been verified")

    async def on_after_reset_password(self, user: User, request: Optional[Request] = None):
        print(f"User {user.id} has reset their password.")
        logging.info(f"User {user.id} has reset their password.")


    async def validate_password(
        self,
        password: str,
        user: UserCreate | User,
    ) -> None:
        if len(password) < 8:
           raise HTTPException(status_code=400, detail="Password should be at least 8 characters")

        if user.email in password:
            raise HTTPException(
                status_code=400, detail="Password should not contain e-mail"
            )
        if not re.search(r"[A-Z]", password):
            raise HTTPException(
                status_code=400, detail="Password should contain at least one uppercase letter"
            )
        if not re.search(r"[a-z]", password):
            raise HTTPException(
                status_code=400, detail="Password should contain at least one lowercase letter"
            )
        if not re.search(r"\d", password):
            raise HTTPException(
                status_code=400, detail="Password should contain at least one digit"
            )
        if not re.search(r"[^A-Za-z0-9]", password):
            raise HTTPException(
                status_code=400, detail="Password should contain at least one special character"
            )
        
    async def create(
        self,
        user_create: UserCreate,
        safe: bool = False,
        request: Optional[Request] = None,
    ) -> User:
        try:
            
            await self.validate_password(user_create.password, user_create)

            if user_create.password != user_create.confirm_password:
                raise HTTPException(status_code=400, detail="Passwords do not match")

            # Check if user already exists
            existing_user = await self.user_db.get_by_email(user_create.email)
            if existing_user:
                raise exceptions.UserAlreadyExists(detail= "user already exists")
            
            role = await Role.find_one(Role.name == "User")
            if not role:
                raise HTTPException(status_code=500, detail="Default role not found")
            
            
            user_dict = (
                user_create.create_update_dict()
                if safe
                else user_create.create_update_dict_superuser()
            )
            print(user_dict)
            password = user_dict.pop("password")

            if password is None:
                _password = None
            else:
                # Hash password
                _password = self.password_helper.hash(password)

            user_dict["hashed_password"] = _password
            user_dict["email"] = user_create.email
            user_dict["is_active"] = False
            user_dict["visited"] = 0
            user_dict["fullname"] = user_create.fullname
            user_dict["organization"] = user_create.organization
            user_dict["designation"] = user_create.designation
            user_dict["question"] = user_create.security_question
            user_dict["answer"] = user_create.security_answer
            user_dict["role_id"] = role.id 
            
        
            # Create user
            created_user = await self.user_db.create(user_dict)
            print(created_user)

            # Trigger after-register event
            await self.on_after_register(created_user, request)

            return created_user

        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Registration failed: {str(e)}")
        

    async def forgot_password(
        self, user: models.UP, request: Optional[Request] = None
    ) -> None:
        """
        Start a forgot password request.

        Triggers the on_after_forgot_password handler on success.

        :param user: The user that forgot its password.
        :param request: Optional FastAPI request that
        triggered the operation, defaults to None.
        :raises UserInactive: The user is inactive.
        """
        if not user.is_active:
            raise exceptions.UserInactive()

        token_data = {
            "sub": str(user.id),
            "password_fgpt": self.password_helper.hash(user.hashed_password),
            "aud": self.reset_password_token_audience,
        }
        token = generate_jwt(
            token_data,
            self.reset_password_token_secret,
            self.reset_password_token_lifetime_seconds,
        )
        await self.on_after_forgot_password(user, token, request)
        return token

    async def get_user_details(
        self,
        user_id:str,
        user_db = Depends(get_user_db)
    ):
        try:
            user_obj_id = BeanieObjectId(user_id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid user ID format")

        # Query the DB
        user = await user_db.find_one({"_id": user_obj_id})

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return await user.to_serializable_dict()