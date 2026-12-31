from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.core.entitlements import get_entitlements
from app.core.rate_limit import rate_limit
from app.core.security import current_user_id
from app.db.session import get_db
from pipeline.ingest import ingest_pdf
from pipeline.storage.pg_store import (
    DOCUMENTS, create_document, delete_document, get_document, list_documents,
    list_messages, reserve_usage,
)

router = APIRouter(prefix="/documents", tags=["documents"])

# Outside anything that is served as files; names are the random document ids.
UPLOAD_DIR = Path(__file__).resolve().parents[2] / "data" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("", dependencies=[rate_limit("upload", 5, 3600)])
def upload(file: UploadFile, background: BackgroundTasks,
                 user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    entitlements = get_entitlements(conn, user_id)
    limits, period = entitlements["limits"], entitlements["period_start"]
    max_bytes = limits["max_file_mb"] * 1024 * 1024
    data = file.file.read(max_bytes + 1)  # never more than needed to know it is too big
    if len(data) > max_bytes:
        raise HTTPException(413, f"File too large (max {limits['max_file_mb']} MB)")
    if not data.startswith(b"%PDF-"):  # the name proves nothing
        raise HTTPException(400, "That file isn't a PDF.")

    # One transaction: if saving fails, the reservation is undone with it.
    with conn.transaction():
        if not reserve_usage(conn, user_id, period, DOCUMENTS, limits["documents"]):
            raise HTTPException(402, "free_limit_documents")
        document_id = create_document(conn, user_id, file.filename, len(data))
        path = UPLOAD_DIR / f"{document_id}.pdf"
        path.write_bytes(data)
    background.add_task(ingest_pdf, user_id, document_id, str(path), period, limits["max_pages"])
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
    file_name = owned_document(conn, user_id, document_id)[0]
    path = UPLOAD_DIR / f"{document_id}.pdf"
    if not path.is_file():
        raise HTTPException(404, "Document not found")
    return FileResponse(path, media_type="application/pdf", filename=file_name,
                        content_disposition_type="inline", headers={"Cache-Control": "private, no-store"})


@router.delete("/{document_id}")
def remove(document_id: UUID, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    if not delete_document(conn, user_id, str(document_id)):
        raise HTTPException(404, "Document not found")
    return {"deleted": str(document_id)}