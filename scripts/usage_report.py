"""Dev: what each user has used and cost in their current period.

    python scripts/usage_report.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so `app` and `pipeline` can be imported

from app.core.entitlements import get_entitlements  # noqa: E402
from pipeline.storage.pg_store import get_conn  # noqa: E402

conn = get_conn()
answers, answer_cost = 0, 0.0
print(f"{'user':<34}{'plan':<6}{'since':<12}{'questions':>9}{'documents':>10}{'cost USD':>11}")
for user_id, email in conn.execute("SELECT id, email FROM users ORDER BY email").fetchall():
    now = get_entitlements(conn, str(user_id))
    since = now["period_start"]
    total = conn.execute(
        "SELECT cost_usd FROM usage_counters WHERE user_id = %s AND period_start = %s", (user_id, since),
    ).fetchone()
    count, cost = conn.execute(
        "SELECT count(*), COALESCE(sum(cost_usd), 0) FROM usage_events "
        "WHERE user_id = %s AND kind = 'question' AND error IS NULL AND (created_at AT TIME ZONE 'UTC')::date >= %s",
        (user_id, since),
    ).fetchone()
    answers, answer_cost = answers + count, answer_cost + float(cost)
    print(f"{email:<34}{now['plan']['id']:<6}{since!s:<12}{now['used']['questions']:>9}"
          f"{now['used']['documents']:>10}{float(total[0]) if total else 0:>11.6f}")

average = f"${answer_cost / answers:.6f} over {answers} model calls" if answers else "no answers logged yet"
print(f"\nAverage cost per question: {average}")
