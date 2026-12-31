from typing import Literal

from fastapi import APIRouter, Depends, Query

from app.api.admin.query import PAGE_SIZE, paged, rows
from app.core.entitlements import CURRENT_PERIOD
from app.db.session import get_admin_db

router = APIRouter()

SORT = {"cost": "cost_usd", "last_seen": "u.last_seen_at", "joined": "u.created_at"}


@router.get("/users")
def users(q: str = "", plan: str = "", status: str = "", sort: Literal["cost", "last_seen", "joined"] = "joined",
          page: int = Query(1, ge=1), conn=Depends(get_admin_db)):
    like = "%" + q.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    found = rows(conn, f"""
        SELECT u.id, u.email, u.name, u.status, u.last_seen_at, u.created_at AS joined, c.plan_id AS plan,
               COALESCE(uc.questions_used, 0) AS questions_used, p.monthly_questions AS question_limit,
               (SELECT count(*) FROM documents d
                 WHERE d.user_id = u.id AND d.deleted_at IS NULL AND d.status <> 'failed') AS documents,
               COALESCE(uc.cost_usd, 0) AS cost_usd, count(*) OVER() AS total
        FROM users u
        JOIN ({CURRENT_PERIOD}) c ON c.user_id = u.id
        JOIN plans p ON p.id = c.plan_id
        LEFT JOIN usage_counters uc ON uc.user_id = u.id AND uc.period_start = c.period_start
        WHERE (u.email ILIKE %(like)s OR COALESCE(u.name, '') ILIKE %(like)s)
          AND (%(plan)s = '' OR c.plan_id = %(plan)s)
          AND (%(status)s = '' OR u.status = %(status)s)
        ORDER BY {SORT[sort]} DESC NULLS LAST, u.id
        LIMIT {PAGE_SIZE} OFFSET %(offset)s
    """, {"like": like, "plan": plan, "status": status, "offset": (page - 1) * PAGE_SIZE})
    return paged(found)
