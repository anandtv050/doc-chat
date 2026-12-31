"""What a user may do right now. Every limit check and every usage number comes from here."""
from fastapi import HTTPException

from app.core.plans import get_plan
from pipeline.storage.pg_store import DOCUMENTS, QUESTIONS, get_usage


# Each user's plan and current period: no active subscription means free, from signup.
CURRENT_PERIOD = (
    "SELECT u.id AS user_id, COALESCE(s.plan_id, 'free') AS plan_id, "
    "(CASE WHEN COALESCE(s.plan_id, 'free') = 'free' THEN u.created_at "
    "      ELSE s.current_period_start END AT TIME ZONE 'UTC')::date AS period_start "
    "FROM users u LEFT JOIN subscriptions s ON s.user_id = u.id AND s.status = 'active'"
)


def _left(limit: int | None, used: int) -> int | None:
    return None if limit is None else max(limit - used, 0)


def get_entitlements(conn, user_id: str) -> dict:
    """The user's plan, current period, limits, usage and what is left. None means unlimited.

    No active subscription means the free plan. The free period starts at signup and never
    resets; a paid one starts at the subscription's current_period_start.
    """
    row = conn.execute(
        f"SELECT plan_id, period_start FROM ({CURRENT_PERIOD}) current WHERE user_id = %s", (user_id,),
    ).fetchone()
    if not row:
        raise HTTPException(401, "User no longer exists")
    plan_id, period_start = row
    plan = get_plan(conn, plan_id)
    limits = {key: plan[key] for key in ("questions", "documents", "max_file_mb", "max_pages")}
    usage = get_usage(conn, user_id, period_start)
    used = {"questions": usage[QUESTIONS], "documents": usage[DOCUMENTS]}
    remaining = {key: _left(limits[key], used[key]) for key in used}
    return {"plan": plan, "period_start": period_start, "limits": limits, "used": used, "remaining": remaining}
