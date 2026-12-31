import secrets
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Cookie, Depends, HTTPException
from fastapi.responses import RedirectResponse

from app.core.config import (
    FRONTEND_URL, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REDIRECT_URI,
)
from app.core.security import create_access_token, verify_google_token
from pipeline.storage.pg_store import get_conn, upsert_google_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/google/login")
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
    response.set_cookie("oauth_state", state, httponly=True, max_age=600, samesite="lax")
    return response


@router.get("/google/callback")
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
    # The token goes in the #fragment, which browsers never send to any server.
    response = RedirectResponse(f"{FRONTEND_URL}/pdf#token={create_access_token(user_id, plan)}", 303)
    response.delete_cookie("oauth_state")
    return response
