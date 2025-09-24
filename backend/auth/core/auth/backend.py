import logging
from typing import Generic

from fastapi import Response, status
from core.model.models import AccessToken

from fastapi_users import models
from fastapi_users.authentication.strategy import (
    Strategy,
    StrategyDestroyNotSupportedError,
)
from fastapi_users.authentication.transport import (
    Transport,
    TransportLogoutNotSupportedError,
)
from fastapi_users.types import DependencyCallable
from fastapi_users.authentication import AuthenticationBackend, Strategy

class AuthBackend(AuthenticationBackend): 
    """
    Combination of an authentication transport and strategy.

    Together, they provide a full authentication method logic.

    :param name: Name of the backend.
    :param transport: Authentication transport instance.
    :param get_strategy: Dependency callable returning
    an authentication strategy instance.
    """

    def __init__(
        self,
        name: str,
        transport: Transport,
        get_strategy: DependencyCallable[Strategy[models.UP, models.ID]],
        get_refresh_strategy: DependencyCallable[Strategy[models.UP, models.ID]]
    ):
        super().__init__(name, transport,get_strategy)
        self.get_refresh_strategy = get_refresh_strategy

    async def login(
        self, strategy: Strategy[models.UP, models.ID], refresh_strategy: Strategy[models.UP, models.ID], user: models.UP
    ) -> Response:
        token = await strategy.write_token(user)
        refresh_token = await refresh_strategy.write_token(user)
        return await self.transport.get_login_response(token,refresh_token)
    
    async def refresh(
            self, strategy: Strategy[models.UP, models.ID], user: models.UP
    )  -> Response:
        token = await strategy.write_token(user)
        return await self.transport.get_login_response(token)
            
    

    async def logout(
        self, strategy: Strategy[models.UP, models.ID], refresh_strategy: Strategy[models.UP, models.ID], user: models.UP, refresh_token:str
    ) -> Response:

        try:
            token_doc = await AccessToken.find_one(AccessToken.user_id == user.id)
            token = token_doc.token if token_doc else None
            await strategy.destroy_token(token,  user)
            await refresh_strategy.destroy_token(refresh_token, user)
        except StrategyDestroyNotSupportedError:
            pass

        try:
            response = await self.transport.get_logout_response()
        except TransportLogoutNotSupportedError:
            response = Response(status_code=status.HTTP_204_NO_CONTENT)

        return response
