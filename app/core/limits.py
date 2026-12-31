"""Plan limits. Enforced here on the server; the web app only displays them."""
from fastapi import HTTPException

from app.core.plans import get_plan
from pipeline.storage.pg_store import count_documents, lock_user


def check_document_limit(conn, user_id: str) -> None:
    """Call inside a transaction: the lock stops two uploads passing the check together."""
    plan, _ = lock_user(conn, user_id)
    limit = get_plan(conn, plan)["documents"]
    if limit is not None and count_documents(conn, user_id) >= limit:
        raise HTTPException(402, "free_limit_documents")


def check_question_limit(conn, user_id: str) -> None:
    """Call inside a transaction: the lock stops two questions passing the check together."""
    plan, questions_used = lock_user(conn, user_id)
    limit = get_plan(conn, plan)["questions"]
    if limit is not None and questions_used >= limit:
        raise HTTPException(402, "free_limit_questions")
