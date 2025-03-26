from fastapi import APIRouter
from services.auth.core.user.user import (
    create_user
    )

router = APIRouter()

router.include_router(create_user,tags=["User Create"])