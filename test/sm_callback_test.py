from fastapi import FastAPI, HTTPException, status,Header
from pydantic import BaseModel
import secrets
import time

app = FastAPI(title="Dummy Token Service (for tests)")

# --- request / response models
class TokenRequest(BaseModel):
    authcode: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds
    issued_at: int

# --- simple in-memory store (only for test/demo)
# maps refresh_token -> access_token metadata
_token_store: dict = {}

# --- configuration (tweak for tests)
ACCESS_TOKEN_EXPIRY = 60 * 10    # 10 minutes
REFRESH_TOKEN_EXPIRY = 60 * 60 * 24 * 30  # 30 days (metadata only)

@app.post("/token", response_model=TokenResponse)
async def get_tokens(body: TokenRequest):
    """
    Exchange an authcode for test tokens.
    This is a dummy implementation for integration testing.
    """
    authcode = body.authcode.strip() if body.authcode else ""
    if not authcode:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="authcode is required")

    # (Optional) simple authcode rule for tests:
    # treat "invalid" as a failing code to simulate upstream rejection
    if authcode.lower() in ("invalid", "bad", "error"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authcode")

    # Generate tokens (unpredictable, suitable for tests)
    access_token = secrets.token_urlsafe(32)
    refresh_token = secrets.token_urlsafe(48)
    now = int(time.time())

    # Persist minimal metadata in memory so refresh/verify endpoints could be supported
    _token_store[refresh_token] = {
        "access_token": access_token,
        "issued_at": now,
        "access_expires_at": now + ACCESS_TOKEN_EXPIRY,
        "refresh_expires_at": now + REFRESH_TOKEN_EXPIRY,
        "authcode": authcode,
    }

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=ACCESS_TOKEN_EXPIRY,
        issued_at=now,
    )

# Optional helpers (handy for tests). You can enable/disable them as needed.

@app.get("/verify")
async def verify(authorization: str = Header(...)):
    """
    Verify whether an access_token (issued by this service) is present and unexpired.
    Returns 200 with metadata if valid, 401 if invalid/expired.
    """
    access_token = authorization.split(" ")[1]
    now = int(time.time())
    for rt, meta in _token_store.items():
        if meta["access_token"] == access_token:
            if meta["access_expires_at"] < now:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="token expired")
            return {
                # "valid": True,
                # "issued_at": meta["issued_at"],
                # "access_expires_at": meta["access_expires_at"],
                # "refresh_expires_at": meta["refresh_expires_at"],
                # "authcode": meta["authcode"],
                "userId": 7,
                "roleName": "MoPSW Admin"
            }
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="token not found")

@app.post("/refresh")
async def refresh(refresh_token: str):
    """
    Exchange a refresh_token for a new access_token (dummy).
    """
    now = int(time.time())
    meta = _token_store.get(refresh_token)
    if not meta:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="refresh token invalid")

    if meta["refresh_expires_at"] < now:
        # remove expired refresh token
        _token_store.pop(refresh_token, None)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="refresh token expired")

    # issue a new access token, keep same refresh token (or you may rotate it)
    new_access = secrets.token_urlsafe(32)
    meta["access_token"] = new_access
    meta["issued_at"] = now
    meta["access_expires_at"] = now + ACCESS_TOKEN_EXPIRY

    return {
        "access_token": new_access,
        "expires_in": ACCESS_TOKEN_EXPIRY,
        "issued_at": now
    }
