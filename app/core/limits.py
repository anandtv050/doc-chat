"""Plan limits. Enforced here on the server; the web app only displays them."""
from fastapi import HTTPException

from app.core.entitlements import get_entitlements
from pipeline.storage.pg_store import lock_user


def check_document_limit(conn, user_id: str) -> None:
    """Call inside a transaction: the lock stops two uploads passing the check together."""
    lock_user(conn, user_id)
    if get_entitlements(conn, user_id)["remaining"]["documents"] == 0:
        raise HTTPException(402, "free_limit_documents")


def check_question_limit(conn, user_id: str) -> None:
    """Call inside a transaction: the lock stops two questions passing the check together."""
    lock_user(conn, user_id)
    if get_entitlements(conn, user_id)["remaining"]["questions"] == 0:
        raise HTTPException(402, "free_limit_questions")
