from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.limits import check_question_limit
from app.core.security import current_user_id
from app.db.session import get_db
from pipeline.generation.answer import answer
from pipeline.storage.pg_store import add_question_used, list_documents, save_exchange

router = APIRouter(tags=["chat"])


class AskRequest(BaseModel):
    question: str
    document_ids: list[str] | None = None


@router.post("/ask")
def ask(body: AskRequest, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    # One transaction: the question is counted only if answering it succeeds.
    with conn.transaction():
        check_question_limit(conn, user_id)  # before anything that calls the LLM
        ready = [str(d[0]) for d in list_documents(conn, user_id) if d[3] == "ready"]
        ids = [i for i in (body.document_ids or ready) if i in ready]
        if not ids:
            raise HTTPException(400, "No ready documents to search")
        result = answer(conn, body.question, user_id, ids)
        add_question_used(conn, user_id)
        # History belongs to one document; the web app always asks about exactly one.
        if len(ids) == 1:
            save_exchange(conn, user_id, ids[0], body.question, result["answer"], result["pages"])
    return result
