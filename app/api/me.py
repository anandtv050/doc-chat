from fastapi import APIRouter, Depends, HTTPException

from app.core.security import current_user_id
from app.db.session import get_db
from pipeline.storage.pg_store import count_documents, get_user

router = APIRouter(tags=["me"])


@router.get("/me")
def me(user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    user = get_user(conn, user_id)
    if not user:
        raise HTTPException(401, "User no longer exists")
    email, name, plan, questions_used = user
    return {"email": email, "name": name, "plan": plan,
            "documents_used": count_documents(conn, user_id), "questions_used": questions_used}
