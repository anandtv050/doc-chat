"""One user: account, usage, documents and model calls. Chat messages are deliberately not here."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.api.admin.query import one, rows
from app.core.entitlements import get_entitlements
from app.db.session import get_admin_db

router = APIRouter()


@router.get("/users/{user_id}")
def user_detail(user_id: UUID, conn=Depends(get_admin_db)):
    user = one(conn, "SELECT id, email, name, role, status, created_at AS joined, last_seen_at "
                     "FROM users WHERE id = %s", (user_id,))
    if not user:
        raise HTTPException(404, "User not found")
    now = get_entitlements(conn, str(user_id))
    period = one(conn, "SELECT cost_usd FROM usage_counters WHERE user_id = %s AND period_start = %s",
                 (user_id, now["period_start"]))
    return {
        "user": user,
        "plan": now["plan"],
        "period_start": now["period_start"],
        "limits": now["limits"],
        "used": now["used"],
        "period_cost_usd": period["cost_usd"] if period else 0,
        "lifetime_cost_usd": one(conn, "SELECT COALESCE(sum(cost_usd), 0) AS cost FROM usage_events "
                                       "WHERE user_id = %s", (user_id,))["cost"],
        "documents": rows(conn, "SELECT id, file_name, page_count, status, error, size_bytes, created_at, deleted_at "
                                "FROM documents WHERE user_id = %s ORDER BY created_at DESC", (user_id,)),
        "events": rows(conn, "SELECT id, created_at, kind, model, tokens_in, tokens_out, cost_usd, latency_ms, error "
                             "FROM usage_events WHERE user_id = %s ORDER BY id DESC LIMIT 50", (user_id,)),
    }
