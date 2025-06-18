from fastapi import Request, HTTPException, Depends
from starlette.status import HTTP_403_FORBIDDEN, HTTP_401_UNAUTHORIZED
import httpx

AUTH_VERIFY_URL = "http://auth_service:8500/api/auth/verify"

async def verify_token(request: Request):
    # Extract Authorization header
    auth_header = request.headers.get("authorization")
    if not auth_header:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Missing Authorization header")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                AUTH_VERIFY_URL,
                headers={"authorization": auth_header},
                timeout=2.0,
            )
    except httpx.RequestError:
        raise HTTPException(status_code=HTTP_403_FORBIDDEN, detail="Auth service unreachable")

    if response.status_code != 200:
        raise HTTPException(status_code=HTTP_403_FORBIDDEN, detail="Invalid or expired token")
    
    token = auth_header.removeprefix("Bearer ").strip()
    data = response.json()
    user = data.get("user")
    # print("verified user details",user, token)
    # return user
    return {
        "user": user,
        "access_token": token
    }
