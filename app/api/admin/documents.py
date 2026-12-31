"""Documents that need a look: failed, or still processing after 10 minutes."""
from fastapi import APIRouter, Depends, Query

from app.api.admin.query import PAGE_SIZE, paged, rows
from app.api.documents import UPLOAD_DIR
from app.db.session import get_admin_db

router = APIRouter()


@router.get("/documents")
def problem_documents(page: int = Query(1, ge=1), conn=Depends(get_admin_db)):
    found = rows(conn, f"""
        SELECT d.id, d.file_name, d.status, d.error, d.size_bytes, d.created_at, u.id AS user_id, u.email,
               count(*) OVER() AS total
        FROM documents d JOIN users u ON u.id = d.user_id
        WHERE d.deleted_at IS NULL
          AND (d.status = 'failed'
               OR (d.status = 'processing' AND d.created_at < now() - interval '10 minutes'))
        ORDER BY d.created_at DESC
        LIMIT {PAGE_SIZE} OFFSET %(offset)s
    """, {"offset": (page - 1) * PAGE_SIZE})
    for row in found:
        path = UPLOAD_DIR / f"{row['id']}.pdf"
        if row["size_bytes"] is None and path.is_file():  # uploaded before sizes were saved
            row["size_bytes"] = path.stat().st_size
        if row["status"] == "processing":
            row["status"] = "stuck"
    return paged(found)
