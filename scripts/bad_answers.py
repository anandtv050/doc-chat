"""Dev: every thumbs-down answer, with what retrieval gave the model.

    python scripts/bad_answers.py

If the page holding the answer is not among the sources, retrieval failed; if it was sent
(marked "sent") and the answer is still wrong, the model failed.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so `pipeline` can be imported

from pipeline.storage.pg_store import get_conn  # noqa: E402

TOP_SOURCES = 3


def number(value) -> str:
    return "-" if value is None else f"{value:.3f}"


def main():
    sys.stdout.reconfigure(errors="replace")  # document text may hold characters the console lacks
    conn = get_conn()
    bad = conn.execute(
        "SELECT m.id, m.text, m.pages, m.top_score, m.llm_called, f.reason, f.comment, d.file_name, q.text "
        "FROM message_feedback f "
        "JOIN messages m ON m.id = f.message_id "
        "JOIN documents d ON d.id = m.document_id "
        # the question is the user's message just before the answer
        "LEFT JOIN LATERAL (SELECT text FROM messages WHERE document_id = m.document_id "
        "  AND user_id = m.user_id AND role = 'user' AND id < m.id ORDER BY id DESC LIMIT 1) q ON TRUE "
        "WHERE f.rating = -1 ORDER BY f.created_at"
    ).fetchall()

    for message_id, answer, pages, top_score, llm_called, reason, comment, file_name, question in bad:
        print(f"\n=== answer {message_id}  ({file_name})")
        print(f"question:  {question}")
        print(f"answer:    {answer}")
        print(f"reason:    {reason or '-'}" + (f"  ({comment})" if comment else ""))
        print(f"cited:     {', '.join(f'p. {page}' for page in pages) or '-'}")
        print(f"top_score: {number(top_score)}" + ("" if llm_called is not False else "  (below threshold: model not called)"))
        sources = conn.execute(
            "SELECT s.rank, c.page_number, s.vector_score, s.keyword_rank, s.rrf_score, s.used_in_prompt "
            "FROM answer_sources s JOIN chunks c ON c.id = s.chunk_id "
            "WHERE s.message_id = %s ORDER BY s.rank LIMIT %s", (message_id, TOP_SOURCES),
        ).fetchall()
        print("sources:" + ("" if sources else "   none recorded"))
        for rank, page, vector_score, keyword_rank, rrf_score, used in sources:
            print(f"  #{rank}  p. {page:<4} vector {number(vector_score)}  keyword rank {keyword_rank or '-':<3} "
                  f"rrf {rrf_score:.4f}  {'sent' if used else 'not sent'}")

    print(f"\n{len(bad)} thumbs-down answer(s)")


main()
