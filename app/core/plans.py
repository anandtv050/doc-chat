"""The plans, read from the `plans` table (see schema.sql). None means unlimited."""

SELECT = "SELECT id, name, price_cents, monthly_questions, max_documents, max_file_mb, max_pages FROM plans"
FIELDS = ("id", "name", "price_cents", "questions", "documents", "max_file_mb", "max_pages")


def _plan(row) -> dict | None:
    return dict(zip(FIELDS, row)) if row else None


def list_plans(conn) -> list[dict]:
    """The plans on offer, cheapest first."""
    return [_plan(row) for row in conn.execute(f"{SELECT} WHERE is_active ORDER BY sort_order")]


def get_plan(conn, plan_id: str) -> dict:
    """An unknown plan name gets the free plan."""
    row = conn.execute(f"{SELECT} WHERE id = %s", (plan_id,)).fetchone()
    return _plan(row or conn.execute(f"{SELECT} WHERE id = 'free'").fetchone())


def next_plan(conn, plan_id: str) -> dict | None:
    """The plan to offer as an upgrade, or None on the highest one."""
    return _plan(conn.execute(
        f"{SELECT} WHERE is_active AND sort_order > (SELECT sort_order FROM plans WHERE id = %s) "
        "ORDER BY sort_order LIMIT 1", (plan_id,),
    ).fetchone())
