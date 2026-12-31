import secrets
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Cookie, HTTPException, Response
from fastapi.responses import RedirectResponse

from app.core.config import (
    COOKIE_SECURE, FRONTEND_URL, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REDIRECT_URI,
    JWT_EXPIRE_HOURS,
)
from app.core.rate_limit import rate_limit
from app.core.security import SESSION_COOKIE, create_access_token, verify_google_token
from pipeline.storage.pg_store import get_conn, upsert_google_user

router = APIRouter(prefix="/auth", tags=["auth"])
AUTH_LIMIT = rate_limit("auth", 10, 60)

# httpOnly: page scripts cannot read the token. Lax: other sites cannot send it with a POST.
COOKIE_FLAGS = {"httponly": True, "samesite": "lax", "secure": COOKIE_SECURE, "path": "/"}


@router.get("/google/login", dependencies=[AUTH_LIMIT])
def google_login():
    state = secrets.token_urlsafe(24)
    params = {
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
    }
    response = RedirectResponse("https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(params))
    response.set_cookie("oauth_state", state, httponly=True, max_age=600, samesite="lax", secure=COOKIE_SECURE)
    return response


@router.get("/google/callback", dependencies=[AUTH_LIMIT])
def google_callback(state: str, code: str | None = None, oauth_state: str | None = Cookie(None)):
    if not oauth_state or not secrets.compare_digest(state, oauth_state):
        raise HTTPException(400, "Invalid OAuth state")
    if not code:  # the user cancelled on Google's screen
        return RedirectResponse(f"{FRONTEND_URL}/pdf", 303)

    token_response = httpx.post("https://oauth2.googleapis.com/token", data={
        "code": code,
        "client_id": GOOGLE_CLIENT_ID,
        "client_secret": GOOGLE_CLIENT_SECRET,
        "redirect_uri": GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    })
    if token_response.status_code != 200:
        # Google's error code says why: invalid_client (id/secret mismatch),
        # redirect_uri_mismatch, or invalid_grant (code already used / expired).
        err = token_response.json()
        raise HTTPException(401, {"google_error": err.get("error"), "description": err.get("error_description")})

    info = verify_google_token(token_response.json()["id_token"])
    conn = get_conn()
    try:
        user_id, plan = upsert_google_user(conn, info["sub"], info["email"].lower(), info.get("name", ""))
    finally:
        conn.close()
    response = RedirectResponse(f"{FRONTEND_URL}/pdf", 303)
    response.set_cookie(SESSION_COOKIE, create_access_token(user_id, plan),
                        max_age=JWT_EXPIRE_HOURS * 3600, **COOKIE_FLAGS)
    response.delete_cookie("oauth_state")
    return response


@router.post("/logout", status_code=204, dependencies=[AUTH_LIMIT])
def logout(response: Response):
    response.delete_cookie(SESSION_COOKIE, **COOKIE_FLAGS)
