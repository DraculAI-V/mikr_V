from core.auth.auth import fastapi_users
from core.schema.schemas import UserCreate, UserRead

create_user = fastapi_users.get_register_router(UserRead, UserCreate)