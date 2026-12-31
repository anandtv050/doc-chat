"""The admin's write actions. Each one and its audit row are saved together or not at all."""
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from psycopg.types.json import Jsonb
from pydantic import BaseModel

from app.api.admin.query import one
from app.core.entitlements import get_entitlements
from app.core.security import require_admin
from app.db.session import get_admin_db

router = APIRouter()


class PlanChange(BaseModel):
    plan: Literal["free", "plus", "pro"]


class Block(BaseModel):
    blocked: bool


def audit(conn, admin_id: str, action: str, user_id: UUID, before: dict, after: dict):
    conn.execute(
        "INSERT INTO admin_audit_log (admin_id, action, target_user_id, details) VALUES (%s, %s, %s, %s)",
        (admin_id, action, user_id, Jsonb({"before": before, "after": after})),
    )


def lock_target(conn, user_id: UUID) -> dict:
    """The user being changed, held until the transaction ends so two actions cannot overlap."""
    user = one(conn, "SELECT id, status FROM users WHERE id = %s FOR NO KEY UPDATE", (user_id,))
    if not user:
        raise HTTPException(404, "User not found")
    return user


def current_plan(conn, user_id: UUID) -> dict:
    now = get_entitlements(conn, str(user_id))
    return {"plan": now["plan"]["id"], "period_start": str(now["period_start"])}


def current_usage(conn, user_id: UUID) -> dict:
    now = get_entitlements(conn, str(user_id))
    return {"period_start": str(now["period_start"]), "questions": now["used"]["questions"],
            "documents": now["used"]["documents"]}


def reset_counters(conn, user_id: UUID):
    """Zero this period's questions and uploads. The cost stays: that money was spent."""
    conn.execute(
        "UPDATE usage_counters SET questions_used = 0, documents_uploaded = 0, updated_at = now() "
        "WHERE user_id = %s AND period_start = %s",
        (user_id, get_entitlements(conn, str(user_id))["period_start"]),
    )


@router.post("/users/{user_id}/plan")
def change_plan(user_id: UUID, body: PlanChange, admin_id: str = Depends(require_admin), conn=Depends(get_admin_db)):
    with conn.transaction():
        lock_target(conn, user_id)
        before = current_plan(conn, user_id)
        conn.execute("UPDATE subscriptions SET status = 'canceled', updated_at = now() "
                     "WHERE user_id = %s AND status = 'active'", (user_id,))
        if body.plan != "free":
            conn.execute(
                "INSERT INTO subscriptions (user_id, plan_id, provider, current_period_start, current_period_end) "
                "VALUES (%s, %s, 'manual', now(), now() + interval '1 month')", (user_id, body.plan),
            )
        audit(conn, admin_id, "change_plan", user_id, before, current_plan(conn, user_id))
    return {"ok": True}


@router.post("/users/{user_id}/renew")
def renew(user_id: UUID, admin_id: str = Depends(require_admin), conn=Depends(get_admin_db)):
    with conn.transaction():
        lock_target(conn, user_id)
        before = current_usage(conn, user_id)
        renewed = conn.execute(
            "UPDATE subscriptions SET current_period_start = now(), "
            "current_period_end = now() + interval '1 month', updated_at = now() "
            "WHERE user_id = %s AND status = 'active' AND plan_id <> 'free' RETURNING id", (user_id,),
        ).fetchone()
        if not renewed:
            raise HTTPException(400, "The free plan has no period to renew")
        # A period is a date: renewing on the day it started reuses that row, so clear it.
        reset_counters(conn, user_id)
        audit(conn, admin_id, "renew_period", user_id, before, current_usage(conn, user_id))
    return {"ok": True}


@router.post("/users/{user_id}/reset-usage")
def reset_usage(user_id: UUID, admin_id: str = Depends(require_admin), conn=Depends(get_admin_db)):
    with conn.transaction():
        lock_target(conn, user_id)
        before = current_usage(conn, user_id)
        reset_counters(conn, user_id)
        audit(conn, admin_id, "reset_usage", user_id, before, current_usage(conn, user_id))
    return {"ok": True}


@router.post("/users/{user_id}/block")
def block(user_id: UUID, body: Block, admin_id: str = Depends(require_admin), conn=Depends(get_admin_db)):
    if body.blocked and str(user_id) == admin_id:
        raise HTTPException(400, "You cannot block your own account")
    with conn.transaction():
        before = {"status": lock_target(conn, user_id)["status"]}
        after = {"status": "blocked" if body.blocked else "active"}
        conn.execute("UPDATE users SET status = %s WHERE id = %s", (after["status"], user_id))
        audit(conn, admin_id, "block_user" if body.blocked else "unblock_user", user_id, before, after)
    return {"ok": True}
