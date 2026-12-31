from fastapi import APIRouter, Depends

from app.core.entitlements import get_entitlements
from app.core.plans import next_plan
from app.core.security import check_account, current_user_id, optional_user_id
from app.db.session import get_db
from pipeline.storage.pg_store import get_user, set_user

router = APIRouter(tags=["me"])


@router.get("/me")
def me(user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    entitlements = get_entitlements(conn, user_id)  # 401 if the user no longer exists
    email, name = get_user(conn, user_id)[:2]
    plan = entitlements["plan"]
    return {"email": email, "name": name, "plan": plan["id"], "plan_name": plan["name"],
            "limits": entitlements["limits"], "upgrade": next_plan(conn, plan["id"]),
            "documents_used": entitlements["used"]["documents"],
            "questions_used": entitlements["used"]["questions"]}


@router.get("/auth/session")
def session(user_id: str | None = Depends(optional_user_id), conn=Depends(get_db)):
    """What the web app asks on load: the same as /me, or null (not an error) when signed out."""
    if not user_id or not get_user(conn, user_id):
        return None
    check_account(conn, user_id)  # 403 when blocked: the web app then says so
    set_user(conn, user_id)
    return me(user_id, conn)
