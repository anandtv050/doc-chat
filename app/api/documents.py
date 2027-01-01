import logging
import os
from urllib.parse import quote
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.core.entitlements import get_entitlements
from app.core.rate_limit import rate_limit
from app.core.security import current_user_id
from app.db.session import get_db
from pipeline.ingest import ingest_pdf
from pipeline.storage.files import file_name, storage
from pipeline.storage.pg_store import (
    DOCUMENTS, create_document, delete_document, get_document, list_documents,
    list_messages, reserve_usage,
)

router = APIRouter(prefix="/documents", tags=["documents"])
log = logging.getLogger("docchat.documents")


@router.post("", dependencies=[rate_limit("upload", 5, 3600)])
def upload(file: UploadFile, background: BackgroundTasks,
                 user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    entitlements = get_entitlements(conn, user_id)
    limits, period = entitlements["limits"], entitlements["period_start"]
    max_bytes = limits["max_file_mb"] * 1024 * 1024
    # Measured and checked where it is, so a large file is never read into memory.
    size = file.file.seek(0, os.SEEK_END)
    if size > max_bytes:
        raise HTTPException(413, f"File too large (max {limits['max_file_mb']} MB)")
    file.file.seek(0)
    if file.file.read(5) != b"%PDF-":  # the name proves nothing
        raise HTTPException(400, "That file isn't a PDF.")

    # One transaction: if saving fails, the reservation is undone with it.
    with conn.transaction():
        if not reserve_usage(conn, user_id, period, DOCUMENTS, limits["documents"]):
            raise HTTPException(402, "free_limit_documents")
        document_id = create_document(conn, user_id, file.filename, size)
        file.file.seek(0)
        storage.save(file_name(document_id), file.file)
    background.add_task(ingest_pdf, user_id, document_id, period, limits["max_pages"])
    return {"document_id": document_id, "status": "processing"}


@router.get("")
def documents(user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    return [{"id": str(d[0]), "file_name": d[1], "page_count": d[2], "status": d[3]}
            for d in list_documents(conn, user_id)]


def owned_document(conn, user_id: str, document_id: UUID):
    """The user's own document, or 404 (also for someone else's, so IDs reveal nothing)."""
    row = get_document(conn, user_id, str(document_id))
    if not row:
        raise HTTPException(404, "Document not found")
    return row


@router.get("/{document_id}")
def document(document_id: UUID, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    file_name, status, page_count, pages_done, questions, error = owned_document(conn, user_id, document_id)
    reason = error.removeprefix("rejected: ") if error and error.startswith("rejected: ") else None
    return {"id": str(document_id), "file_name": file_name, "status": status, "page_count": page_count,
            "pages_done": pages_done, "suggested_questions": questions or [], "error": reason}


@router.get("/{document_id}/messages")
def document_messages(document_id: UUID, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    owned_document(conn, user_id, document_id)
    return [{"id": message_id, "role": role, "text": text, "pages": pages or [], "my_rating": rating}
            for message_id, role, text, pages, rating in list_messages(conn, user_id, str(document_id))]


@router.get("/{document_id}/file")
def document_file(document_id: UUID, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    title = owned_document(conn, user_id, document_id)[0]
    found = storage.open(file_name(document_id))
    if not found:
        raise HTTPException(404, "Document not found")
    size, pieces = found
    return StreamingResponse(pieces, media_type="application/pdf", headers={
        "Cache-Control": "private, no-store",
        "Content-Length": str(size),
        "Content-Disposition": f"inline; filename*=UTF-8''{quote(title)}"})


@router.delete("/{document_id}")
def remove(document_id: UUID, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    if not delete_document(conn, user_id, str(document_id)):
        raise HTTPException(404, "Document not found")
    try:
        storage.delete(file_name(document_id))
    except Exception as e:  # the document is gone either way; note the file left behind
        log.warning("document=%s file_not_deleted error=%s", document_id, type(e).__name__)
    return {"deleted": str(document_id)}