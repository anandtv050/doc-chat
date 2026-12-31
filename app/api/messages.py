from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from app.core.security import current_user_id
from app.db.session import get_db
from pipeline.storage.pg_store import (
    delete_feedback, get_answer_document, record_usage, save_feedback,
)

router = APIRouter(prefix="/messages", tags=["messages"])


class Feedback(BaseModel):
    rating: Literal[1, -1]
    reason: Literal["wrong_answer", "not_in_document", "incomplete", "wrong_page", "other"] | None = None
    comment: str | None = Field(None, max_length=500)


class Event(BaseModel):
    kind: Literal["citation_click", "copy"]


def owned_answer(conn, user_id: str, message_id: int) -> str:
    """The document of the user's own assistant message, or 404 (also for anyone else's)."""
    document_id = get_answer_document(conn, user_id, message_id)
    if not document_id:
        raise HTTPException(404, "Message not found")
    return document_id


@router.put("/{message_id}/feedback", status_code=204)
def vote(message_id: int, body: Feedback, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    """One vote per answer; sending again replaces it."""
    owned_answer(conn, user_id, message_id)
    comment = (body.comment or "").strip() or None
    save_feedback(conn, user_id, message_id, body.rating, body.reason, comment)
    return Response(status_code=204)


@router.delete("/{message_id}/feedback", status_code=204)
def unvote(message_id: int, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    owned_answer(conn, user_id, message_id)
    delete_feedback(conn, user_id, message_id)
    return Response(status_code=204)


@router.post("/{message_id}/events", status_code=204)
def event(message_id: int, body: Event, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    """What people do with an answer. No model is involved, so no tokens or cost."""
    document_id = owned_answer(conn, user_id, message_id)
    record_usage(conn, user_id, body.kind, None, 0, 0, 0, document_id=document_id, message_id=message_id)
    return Response(status_code=204)
