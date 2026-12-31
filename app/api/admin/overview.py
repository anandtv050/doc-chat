from fastapi import APIRouter, Depends, HTTPException

from app.api.admin.query import one, rows
from app.db.session import get_admin_db

router = APIRouter()

# Days are UTC. "Today" is days=1.
SINCE = "(date_trunc('day', now() AT TIME ZONE 'UTC') - make_interval(days => %(days)s - 1)) AT TIME ZONE 'UTC'"

CARDS = f"""
WITH since AS (SELECT {SINCE} AS t),
new_users AS (
    SELECT u.id, EXISTS (SELECT 1 FROM subscriptions s WHERE s.user_id = u.id
                         AND s.status = 'active' AND s.plan_id <> 'free') AS paid
    FROM users u, since WHERE u.created_at >= since.t),
cost AS (SELECT e.* FROM usage_events e, since WHERE e.created_at >= since.t),
votes AS (SELECT f.rating FROM message_feedback f, since WHERE f.updated_at >= since.t),
docs AS (SELECT d.status FROM documents d, since WHERE d.created_at >= since.t)
SELECT
    (SELECT count(*) FROM new_users) AS signups,
    (SELECT count(*) FROM new_users WHERE paid) AS paid_signups,
    (SELECT count(*) FROM (
        SELECT user_id FROM cost
        UNION SELECT u.id FROM users u, since WHERE u.last_seen_at >= since.t) a) AS active_users,
    (SELECT count(*) FROM messages m, since WHERE m.role = 'assistant' AND m.created_at >= since.t) AS questions,
    (SELECT count(*) FROM docs) AS uploads,
    (SELECT count(*) FROM docs WHERE status = 'failed') AS failed_uploads,
    (SELECT COALESCE(sum(cost_usd), 0) FROM cost) AS cost_usd,
    (SELECT avg(cost_usd) FROM cost WHERE kind = 'question' AND error IS NULL) AS cost_per_question,
    (SELECT count(*) FROM votes WHERE rating = 1) AS thumbs_up,
    (SELECT count(*) FROM votes WHERE rating = -1) AS thumbs_down
"""

DAILY = f"""
SELECT day::date AS day,
    (SELECT count(*) FROM messages m WHERE m.role = 'assistant'
        AND (m.created_at AT TIME ZONE 'UTC')::date = day::date) AS questions,
    (SELECT COALESCE(sum(cost_usd), 0) FROM usage_events e
        WHERE (e.created_at AT TIME ZONE 'UTC')::date = day::date) AS cost_usd
FROM generate_series(({SINCE}) AT TIME ZONE 'UTC', now() AT TIME ZONE 'UTC', interval '1 day') AS day
ORDER BY day DESC
"""


@router.get("/overview")
def overview(days: int = 7, conn=Depends(get_admin_db)):
    if days not in (1, 7, 30):
        raise HTTPException(400, "days must be 1, 7 or 30")
    # One day makes a poor chart: show the week around it.
    return {"days": days, "cards": one(conn, CARDS, {"days": days}),
            "daily": rows(conn, DAILY, {"days": max(days, 7)})}
