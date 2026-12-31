from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Cookie, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from app.core.config import GOOGLE_CLIENT_ID, JWT_EXPIRE_HOURS, JWT_SECRET

ALGORITHM = "HS256"
SESSION_COOKIE = "docchat_session"
# The web app sends the cookie; scripts and /docs may send "Authorization: Bearer" instead.
bearer = HTTPBearer(auto_error=False)


def verify_google_token(token: str) -> dict:
    """Check the Google id_token signature, audience and expiry. Returns its claims."""
    try:
        # Allow a few seconds of clock drift: a PC clock a little behind Google's makes
        # a fresh token look "used too early" otherwise.
        return id_token.verify_oauth2_token(
            token, google_requests.Request(), GOOGLE_CLIENT_ID, clock_skew_in_seconds=10,
        )
    except ValueError as exc:
        raise HTTPException(401, f"Invalid Google token: {exc}") from exc


def create_access_token(user_id: str, plan: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": user_id, "plan": plan, "iat": now, "exp": now + timedelta(hours=JWT_EXPIRE_HOURS)}
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)


def request_token(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    cookie: str | None = Cookie(None, alias=SESSION_COOKIE),
) -> str | None:
    """The token from the Authorization header, else from the login cookie."""
    return creds.credentials if creds else cookie


def current_user(token: str | None = Depends(request_token)) -> dict:
    """FastAPI dependency: the logged-in user."""
    if not token:
        raise HTTPException(401, "Not authenticated")
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
    except jwt.PyJWTError as exc:
        raise HTTPException(401, "Invalid or expired token") from exc
    return {"id": payload["sub"], "plan": payload["plan"]}


def current_user_id(user: dict = Depends(current_user)) -> str:
    """FastAPI dependency: just the logged-in user's ID."""
    return user["id"]


def optional_user_id(token: str | None = Depends(request_token)) -> str | None:
    """Like current_user_id, but None instead of 401 when nobody is signed in."""
    try:
        return current_user(token)["id"]
    except HTTPException:
        return None
