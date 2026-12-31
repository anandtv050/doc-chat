from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.entitlements import get_entitlements
from app.core.security import current_user_id
from app.db.session import get_db
from pipeline.generation.answer import answer
from pipeline.storage.pg_store import (
    QUESTIONS, list_documents, release_usage, reserve_usage, save_exchange,
)

router = APIRouter(tags=["chat"])


class AskRequest(BaseModel):
    question: str
    document_ids: list[str] | None = None


@router.post("/ask")
def ask(body: AskRequest, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    entitlements = get_entitlements(conn, user_id)
    period = entitlements["period_start"]
    # Reserve before calling the LLM (committed at once, so no lock is held while it runs).
    if not reserve_usage(conn, user_id, period, QUESTIONS, entitlements["limits"]["questions"]):
        raise HTTPException(402, "free_limit_questions")
    try:
        ready = [str(d[0]) for d in list_documents(conn, user_id) if d[3] == "ready"]
        ids = [i for i in (body.document_ids or ready) if i in ready]
        if not ids:
            raise HTTPException(400, "No ready documents to search")
        result = answer(conn, body.question, user_id, ids)
        # History belongs to one document; the web app always asks about exactly one.
        if len(ids) == 1:
            save_exchange(conn, user_id, ids[0], body.question, result["answer"], result["pages"])
    except BaseException:
        release_usage(conn, user_id, period, QUESTIONS)  # not answered: give it back
        raise
    return result
