from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Cookie, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from app.core.config import GOOGLE_CLIENT_ID, JWT_EXPIRE_HOURS, JWT_SECRET
from app.db.session import get_db
from pipeline.storage.pg_store import set_user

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


def load_user(conn, user_id: str):
    """(role, status) from the database, or None. Notes "last seen", at most every 5 minutes."""
    return conn.execute(
        "WITH seen AS (UPDATE users SET last_seen_at = now() WHERE id = %s "
        "  AND (last_seen_at IS NULL OR last_seen_at < now() - interval '5 minutes')) "
        "SELECT role, status FROM users WHERE id = %s",
        (user_id, user_id),
    ).fetchone()


def check_account(conn, user_id: str) -> None:
    row = load_user(conn, user_id)
    if not row:
        raise HTTPException(401, "User no longer exists")
    if row[1] == "blocked":
        raise HTTPException(403, "Your account is suspended")


def current_user_id(user: dict = Depends(current_user), conn=Depends(get_db)) -> str:
    """FastAPI dependency for every user API: the logged-in user's ID, unless blocked."""
    check_account(conn, user["id"])
    set_user(conn, user["id"])  # the same connection the route gets
    return user["id"]


def admin_user_id(conn, token: str | None) -> str | None:
    """The user's ID if the DATABASE says they are an active admin, else None."""
    try:
        user_id = current_user(token)["id"]
    except HTTPException:
        return None
    row = load_user(conn, user_id)
    return user_id if row and row == ("admin", "active") else None


def require_admin(token: str | None = Depends(request_token), conn=Depends(get_db)) -> str:
    """For /api/3eye: 404, not 403, so the panel is not revealed."""
    admin_id = admin_user_id(conn, token)
    if not admin_id:
        raise HTTPException(404, "Not Found")
    return admin_id


def optional_user_id(token: str | None = Depends(request_token)) -> str | None:
    """Like current_user_id, but None instead of 401 when nobody is signed in."""
    try:
        return current_user(token)["id"]
    except HTTPException:
        return None
