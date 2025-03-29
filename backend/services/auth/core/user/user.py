from services.auth.core.auth.auth import fastapi_users
from services.auth.core.schema.schemas import UserCreate, UserRead

create_user = fastapi_users.get_register_router(UserRead, UserCreate)