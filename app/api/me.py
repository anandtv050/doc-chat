from fastapi import APIRouter, Depends, HTTPException

from app.core.plans import get_plan, next_plan
from app.core.security import current_user_id, optional_user_id
from app.db.session import get_db
from pipeline.storage.pg_store import count_documents, get_user

router = APIRouter(tags=["me"])


@router.get("/me")
def me(user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    user = get_user(conn, user_id)
    if not user:
        raise HTTPException(401, "User no longer exists")
    email, name, plan, questions_used = user
    current = get_plan(conn, plan)
    return {"email": email, "name": name, "plan": current["id"], "plan_name": current["name"],
            "limits": {key: current[key] for key in ("documents", "questions", "max_file_mb")},
            "upgrade": next_plan(conn, current["id"]),
            "documents_used": count_documents(conn, user_id), "questions_used": questions_used}


@router.get("/auth/session")
def session(user_id: str | None = Depends(optional_user_id), conn=Depends(get_db)):
    """What the web app asks on load: the same as /me, or null (not an error) when signed out."""
    if not user_id or not get_user(conn, user_id):
        return None
    return me(user_id, conn)
