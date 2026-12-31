from fastapi import APIRouter, Depends, Query

from app.api.admin.query import PAGE_SIZE, paged, rows
from app.db.session import get_admin_db

router = APIRouter()


@router.get("/audit")
def audit_log(page: int = Query(1, ge=1), conn=Depends(get_admin_db)):
    return paged(rows(conn, f"""
        SELECT l.id, l.created_at, l.action, l.details, a.email AS admin_email,
               l.target_user_id, t.email AS target_email, count(*) OVER() AS total
        FROM admin_audit_log l
        JOIN users a ON a.id = l.admin_id
        LEFT JOIN users t ON t.id = l.target_user_id
        ORDER BY l.id DESC
        LIMIT {PAGE_SIZE} OFFSET %(offset)s
    """, {"offset": (page - 1) * PAGE_SIZE}))
