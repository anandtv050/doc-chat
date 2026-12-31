from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.core.limits import check_document_limit
from app.core.security import current_user_id
from app.db.session import get_db
from pipeline.ingest import ingest_pdf
from pipeline.storage.pg_store import (
    create_document, delete_document, get_document, list_documents,
    list_messages,
)

router = APIRouter(prefix="/documents", tags=["documents"])

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_MB = 25


@router.post("")
def upload(file: UploadFile, background: BackgroundTasks,
                 user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    data = file.file.read()
    if len(data) > MAX_MB * 1024 * 1024:
        raise HTTPException(413, f"File too large (max {MAX_MB} MB)")

    with conn.transaction():
        check_document_limit(conn, user_id)
        document_id = create_document(conn, user_id, file.filename)
        path = UPLOAD_DIR / f"{document_id}.pdf"
        path.write_bytes(data)
    background.add_task(ingest_pdf, user_id, document_id, str(path))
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
    file_name, status, page_count, pages_done, questions = owned_document(conn, user_id, document_id)
    return {"id": str(document_id), "file_name": file_name, "status": status, "page_count": page_count,
            "pages_done": pages_done, "suggested_questions": questions or []}


@router.get("/{document_id}/messages")
def document_messages(document_id: UUID, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    owned_document(conn, user_id, document_id)
    return [{"role": role, "text": text, "pages": pages or []}
            for role, text, pages in list_messages(conn, user_id, str(document_id))]


@router.get("/{document_id}/file")
def document_file(document_id: UUID, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    file_name = owned_document(conn, user_id, document_id)[0]
    path = UPLOAD_DIR / f"{document_id}.pdf"
    if not path.is_file():
        raise HTTPException(404, "Document not found")
    return FileResponse(path, media_type="application/pdf", filename=file_name,
                        content_disposition_type="inline", headers={"Cache-Control": "private, no-store"})


@router.delete("/{document_id}")
def remove(document_id: str, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    if not delete_document(conn, user_id, document_id):
        raise HTTPException(404, "Document not found")
    return {"deleted": document_id}