import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.entitlements import get_entitlements
from app.core.rate_limit import rate_limit
from app.core.security import current_user_id
from app.db.session import get_db
from pipeline.generation.answer import answer
from pipeline.generation.llm import ChatError
from pipeline.generation.safety import is_not_found
from pipeline.storage.pg_store import (
    QUESTIONS, list_documents, release_usage, reserve_usage, save_exchange, save_sources,
)
from pipeline.usage import log_call, log_failure

router = APIRouter(tags=["chat"])

MAX_QUESTION_CHARS = 1000
log = logging.getLogger("docchat.chat")


class AskRequest(BaseModel):
    question: str
    document_ids: list[str] | None = None


@router.post("/ask", dependencies=[rate_limit("ask", 20, 60)])
def ask(body: AskRequest, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    if not body.question.strip():
        raise HTTPException(400, "Type a question first.")
    if len(body.question) > MAX_QUESTION_CHARS:
        raise HTTPException(400, f"Your question is too long. Keep it under {MAX_QUESTION_CHARS:,} characters.")
    entitlements = get_entitlements(conn, user_id)
    period = entitlements["period_start"]
    # Reserve before calling the LLM (committed at once, so no lock is held while it runs).
    if not reserve_usage(conn, user_id, period, QUESTIONS, entitlements["limits"]["questions"]):
        raise HTTPException(402, "free_limit_questions")
    try:
        ready = [str(d[0]) for d in list_documents(conn, user_id) if d[3] == "ready"]
        ids = body.document_ids or ready
        if any(i not in ready for i in ids):  # someone else's, missing or unfinished
            raise HTTPException(404, "Document not found")
        if not ids:
            raise HTTPException(400, "No ready documents to search")
        try:
            result = answer(conn, body.question, user_id, ids)
        except ChatError as e:
            log_failure(conn, user_id, "question", e.model, e, latency_ms=e.latency_ms,
                        document_id=ids[0] if len(ids) == 1 else None)
            if e.filtered:
                raise HTTPException(400, "The AI provider's safety filter blocked this. The question or text in the document can set it off.") from e
            raise HTTPException(502, "The answer service didn't respond. Please try again.") from e
        usage = result.pop("usage", None)  # None when no model was called
        sources = result.pop("sources", [])
        # History belongs to one document; the web app always asks about exactly one.
        document_id, message_id = (ids[0] if len(ids) == 1 else None), None
        try:
            if document_id:
                message_id = save_exchange(conn, user_id, document_id, body.question,
                                           result["answer"], result["pages"],
                                           result.get("top_score"), result.get("llm_called"))
                record_sources(conn, message_id, sources)
        finally:  # the call is paid for even if saving the history failed
            if usage:
                log_call(conn, user_id, "question", usage.model, usage.tokens_in, usage.tokens_out,
                         latency_ms=usage.latency_ms, document_id=document_id,
                         message_id=message_id, period_start=period)
    except BaseException:
        release_usage(conn, user_id, period, QUESTIONS)  # not answered: give it back
        raise
    log.info("user=%s message=%s model_called=%s", user_id, message_id, result.get("llm_called"))
    if is_not_found(result["answer"]):
        release_usage(conn, user_id, period, QUESTIONS)  # nothing found: not counted
    return {**result, "message_id": message_id}


def record_sources(conn, message_id: int, sources: list[dict]):
    """For debugging answers later. A failure here must not lose the answer."""
    try:
        save_sources(conn, message_id, sources)
    except Exception as e:
        log.warning("message=%s sources_not_saved error=%s", message_id, type(e).__name__)
