"""Free plan limits. Enforced here on the server; the web app only displays them."""
from fastapi import HTTPException

from pipeline.storage.pg_store import count_documents, lock_user

FREE_DOCUMENTS = 1
FREE_QUESTIONS = 1


def check_document_limit(conn, user_id: str) -> None:
    """Call inside a transaction: the lock stops two uploads passing the check together."""
    plan, _ = lock_user(conn, user_id)
    if plan == "free" and count_documents(conn, user_id) >= FREE_DOCUMENTS:
        raise HTTPException(402, "free_limit_documents")


def check_question_limit(conn, user_id: str) -> None:
    """Call inside a transaction: the lock stops two questions passing the check together."""
    plan, questions_used = lock_user(conn, user_id)
    if plan == "free" and questions_used >= FREE_QUESTIONS:
        raise HTTPException(402, "free_limit_questions")
