from fastapi import APIRouter
from core.user.user import (
    create_user
    )

router = APIRouter()

router.include_router(create_user,tags=["User Create"])