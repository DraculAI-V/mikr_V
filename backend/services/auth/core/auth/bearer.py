import logging
from fastapi import Response, logger, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel

from fastapi_users.authentication.transport.base import (
    Transport,
    TransportLogoutNotSupportedError,
)
from fastapi_users.openapi import OpenAPIResponseType
from fastapi_users.schemas import model_dump
from fastapi_users.authentication.transport.bearer import BearerTransport,BearerResponse
from services.auth.config import auth_settings

logger = logging.getLogger(__name__)


class MyBearerResponse(BearerResponse):
    access_token: str
    access_token_time : int
    refresh_token: str | None 
    refresh_token_time: int | None 
    token_type: str




class MyBearerTransport(BearerTransport):
    scheme: OAuth2PasswordBearer

    def __init__(self, tokenUrl: str):
        self.scheme = OAuth2PasswordBearer(tokenUrl, auto_error=False)

    async def get_login_response(self, access_token: str, refresh_token: str = None) -> Response:
        bearer_response = MyBearerResponse(
                                access_token=access_token,
                                access_token_time = auth_settings.access_lifetime_sec,
                                refresh_token=refresh_token,
                                refresh_token_time=auth_settings.refresh_lifetime_sec if refresh_token else None,
                                token_type="bearer")
        logger.info(f"token, {bearer_response}")
        # return JSONResponse(model_dump(bearer_response))
        response_data = bearer_response.model_dump(exclude_none=True)
        return JSONResponse(response_data)


    async def get_logout_response(self) -> Response:
        raise TransportLogoutNotSupportedError()

    @staticmethod
    def get_openapi_login_responses_success() -> OpenAPIResponseType:
        return {
            status.HTTP_200_OK: {
                "model": BearerResponse,
                "content": {
                    "application/json": {
                        "example": {
                            "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ1"
                            "c2VyX2lkIjoiOTIyMWZmYzktNjQwZi00MzcyLTg2Z"
                            "DMtY2U2NDJjYmE1NjAzIiwiYXVkIjoiZmFzdGFwaS"
                            "11c2VyczphdXRoIiwiZXhwIjoxNTcxNTA0MTkzfQ."
                            "M10bjOe45I5Ncu_uXvOmVV8QxnL-nZfcH96U90JaocI",
                            "token_type": "bearer",
                        }
                    }
                },
            },
        }

    @staticmethod
    def get_openapi_logout_responses_success() -> OpenAPIResponseType:
        return {}
