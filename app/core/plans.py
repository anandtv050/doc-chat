"""The plans. Keep in step with frontend/src/plans.js. None means unlimited. No payments yet."""

PLANS = {
    "free": {"name": "Free", "price_usd": 0, "documents": 1, "questions": 1},
    "plus": {"name": "Plus", "price_usd": 5, "documents": None, "questions": None},
    "pro": {"name": "Pro", "price_usd": 12, "documents": None, "questions": None},
}


def plan_limits(plan: str) -> dict:
    """An unknown plan name gets the free limits."""
    return PLANS.get(plan, PLANS["free"])
