"""What a user may do right now. Every limit check and every usage number comes from here."""
from fastapi import HTTPException

from app.core.plans import get_plan
from pipeline.storage.pg_store import DOCUMENTS, QUESTIONS, get_usage


def _left(limit: int | None, used: int) -> int | None:
    return None if limit is None else max(limit - used, 0)


def get_entitlements(conn, user_id: str) -> dict:
    """The user's plan, current period, limits, usage and what is left. None means unlimited.

    No active subscription means the free plan. The free period starts at signup and never
    resets; a paid one starts at the subscription's current_period_start.
    """
    row = conn.execute(
        "SELECT COALESCE(s.plan_id, 'free'), "
        "(CASE WHEN COALESCE(s.plan_id, 'free') = 'free' THEN u.created_at "
        "      ELSE s.current_period_start END AT TIME ZONE 'UTC')::date "
        "FROM users u LEFT JOIN subscriptions s ON s.user_id = u.id AND s.status = 'active' "
        "WHERE u.id = %s",
        (user_id,),
    ).fetchone()
    if not row:
        raise HTTPException(401, "User no longer exists")
    plan_id, period_start = row
    plan = get_plan(conn, plan_id)
    limits = {key: plan[key] for key in ("questions", "documents", "max_file_mb")}
    usage = get_usage(conn, user_id, period_start)
    used = {"questions": usage[QUESTIONS], "documents": usage[DOCUMENTS]}
    remaining = {key: _left(limits[key], used[key]) for key in used}
    return {"plan": plan, "period_start": period_start, "limits": limits, "used": used, "remaining": remaining}
