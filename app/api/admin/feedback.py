"""Rated answers only, with what retrieval gave the model."""
from typing import Literal

from fastapi import APIRouter, Depends, Query

from app.api.admin.query import PAGE_SIZE, paged, rows
from app.db.session import get_admin_db

router = APIRouter()


@router.get("/feedback")
def feedback(rating: Literal["", "1", "-1"] = "",
             reason: Literal["", "wrong_answer", "not_in_document", "incomplete", "wrong_page", "other"] = "",
             page: int = Query(1, ge=1), conn=Depends(get_admin_db)):
    found = rows(conn, f"""
        SELECT f.id, f.rating, f.reason, f.comment, f.updated_at AS rated_at, m.id AS message_id,
               m.text AS answer, m.pages, m.top_score, m.llm_called, d.file_name, q.text AS question,
               count(*) OVER() AS total
        FROM message_feedback f
        JOIN messages m ON m.id = f.message_id
        JOIN documents d ON d.id = m.document_id
        -- the question is the user's message just before the answer
        LEFT JOIN LATERAL (SELECT text FROM messages WHERE document_id = m.document_id
            AND user_id = m.user_id AND role = 'user' AND id < m.id ORDER BY id DESC LIMIT 1) q ON TRUE
        WHERE (%(rating)s = '' OR f.rating::text = %(rating)s)
          AND (%(reason)s = '' OR f.reason = %(reason)s)
        ORDER BY f.updated_at DESC, f.id DESC
        LIMIT {PAGE_SIZE} OFFSET %(offset)s
    """, {"rating": rating, "reason": reason, "offset": (page - 1) * PAGE_SIZE})

    by_message = {row["message_id"]: [] for row in found}
    for source in rows(conn, "SELECT s.message_id, c.page_number AS page, s.rank, s.vector_score, s.keyword_rank, "
                             "s.rrf_score, s.used_in_prompt FROM answer_sources s JOIN chunks c ON c.id = s.chunk_id "
                             "WHERE s.message_id = ANY(%s) ORDER BY s.rank", (list(by_message),)):
        by_message[source.pop("message_id")].append(source)
    for row in found:
        row["sources"] = by_message[row["message_id"]]
    return paged(found)
