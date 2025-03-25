from fastapi import FastAPI
from cmath import e
import logging
from fastapi import FastAPI,Depends,Request,Response
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError,HTTPException
from fastapi.responses import JSONResponse
from fastapi.openapi.docs import (
    get_redoc_html,
    get_swagger_ui_html,
    get_swagger_ui_oauth2_redirect_html,
)
from fastapi.staticfiles import StaticFiles
from beanie import init_beanie
from contextlib import asynccontextmanager

from config.auth import database
from pydantic import ValidationError
from services.auth.core.model.models import AccessToken, RefreshToken, User
from services.auth.routes.routes import router as user_routes
from services.auth.core.auth.auth import router as auth_routers
# from app.core.auth.auth import router as auth_routers


from services.auth.core.dependencies import initialize as database_initialize



# logging.basicConfig(filename='logs/logs.log',filemode="w",encoding='utf-8',level=logging.INFO)
# logging.debug()
#logging.info()
# logging.warning()
# logging.error()
# logging.critical()

@asynccontextmanager
async def lifespan(app : FastAPI):
    try:
        await init_beanie(
        database=database,
        document_models=[
                User, 
                AccessToken,
                RefreshToken
            
            ]
        )
        logging.info("MongoDB Initialized successfully")
    except Exception:
        # logging.critical("MongoDB Initialization failed:\n",Exception)
        logging.critical("MongoDB Initialization failed: %s", e)

    
    await database_initialize()
    logging.info("Server Started")

    yield
    
    logging.info("Server ShutDown")


app = FastAPI(
    debug=True,
    title="RISapp",
    version="0.0.1",
    redirect_slashes=True,
    lifespan=lifespan,
    docs_url="/docs", 
    redoc_url="/redoc",
)


@app.exception_handler(HTTPException)
async def http_handler(request: Request,exc:HTTPException):
    return JSONResponse(
            status_code=exc.status_code,
            content=f"{exc.detail}"
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(status_code=400, content={"message": "Invalid Request"})

@app.exception_handler(ValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(status_code=400, content={"message": "Invalid Request"})


app.add_middleware(
    CORSMiddleware,
    allow_origins = ['*'],
    allow_credentials=True,
    allow_methods=['GET','POST','OPTIONS'],
    # allow_headers=['*'],
    allow_headers=['Cache-Control',
                   'Content-Language',
                   'Content-Length',
                   'Content-Type',
                   'Expires',
                   'Last-Modified',
                   'Pragma',
                   'Authorization'
                ]
)

@app.middleware("http")
async def cache_control(request: Request, call_next):
    if "X-Forwarded-Host" in request.headers:
        # logging.info(f"Ip to be blocked {request.headers['Origin']}")
        return Response("X-Forwarded-Host header is not allowed", status_code=403)
    
    if "X-HTTP-Method-Override" in request.headers:
        # logging.info(f"Ip to be blocked {request.headers['Origin']}")
        return Response("X-Forwarded-Host header is not allowed", status_code=403)

    try:

        response: Response = await call_next(request)
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    except HTTPException as e:
        return JSONResponse(content=e.detail,status_code=e.status_code)
    except Exception as e:
        return JSONResponse(content={"message": "Internal Server Error"}, status_code=500)


app.include_router( 
    user_routes,
    prefix="/api/user",
    tags=["Users"]
)

app.include_router(
    auth_routers, 
    prefix= "/z",
    tags=["Auth"]
)





