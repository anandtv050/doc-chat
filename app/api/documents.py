from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, UploadFile

from app.core.security import current_user_id
from app.db.session import get_db
from pipeline.ingest import ingest_pdf
from pipeline.storage.pg_store import create_document, delete_document, list_documents

router = APIRouter(prefix="/documents", tags=["documents"])

UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MAX_MB = 25


@router.post("")
async def upload(file: UploadFile, background: BackgroundTasks,
                 user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are supported")
    data = await file.read()
    if len(data) > MAX_MB * 1024 * 1024:
        raise HTTPException(413, f"File too large (max {MAX_MB} MB)")

    document_id = create_document(conn, user_id, file.filename)
    path = UPLOAD_DIR / f"{document_id}.pdf"
    path.write_bytes(data)
    background.add_task(ingest_pdf, user_id, document_id, str(path))
    return {"document_id": document_id, "status": "processing"}


@router.get("")
def documents(user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    return [{"id": str(d[0]), "file_name": d[1], "page_count": d[2], "status": d[3]}
            for d in list_documents(conn, user_id)]


@router.delete("/{document_id}")
def remove(document_id: str, user_id: str = Depends(current_user_id), conn=Depends(get_db)):
    if not delete_document(conn, user_id, document_id):
        raise HTTPException(404, "Document not found")
    return {"deleted": document_id}