"""Sliding-window rate limits, per IP address and per signed-in user.

Counts live in this process: with more than one server process or machine, each keeps its own,
so move them to the database or Redis then.
"""
import math
import threading
import time
from collections import deque

from fastapi import Depends, HTTPException, Request

from app.core.config import IS_PROD
from app.core.security import optional_user_id

MAX_KEYS = 10_000  # beyond this, forget keys with nothing recent
_hits: dict[tuple, deque] = {}
_lock = threading.Lock()


def reset():
    with _lock:
        _hits.clear()


def _check(keys: list[tuple], limit: int, seconds: int):
    now = time.monotonic()
    with _lock:
        if len(_hits) > MAX_KEYS:
            for key in [k for k, times in _hits.items() if not times or times[-1] < now - 3600]:
                del _hits[key]
        queues = [_hits.setdefault(key, deque()) for key in keys]
        for queue in queues:
            while queue and queue[0] <= now - seconds:
                queue.popleft()
        full = [queue for queue in queues if len(queue) >= limit]
        if full:  # refused requests are not counted, so waiting always works
            wait = math.ceil(max(queue[0] for queue in full) + seconds - now)
            when = f"{math.ceil(wait / 60)} minutes" if wait > 60 else "a minute"
            raise HTTPException(429, f"Too many requests. Please try again in {when}.",
                                headers={"Retry-After": str(max(wait, 1))})
        for queue in queues:
            queue.append(now)


def client_ip(request: Request) -> str:
    """The visitor's address. In production Render's edge (Cloudflare) sets CF-Connecting-IP and
    overwrites whatever a visitor sent; X-Forwarded-For can be made up."""
    if IS_PROD and (address := request.headers.get("cf-connecting-ip")):
        return address
    return request.client.host if request.client else "?"


def rate_limit(name: str, limit: int, seconds: int):
    """A route dependency: at most `limit` calls in `seconds` from one address, and from one user."""
    def dependency(request: Request, user_id: str | None = Depends(optional_user_id)):
        keys = [(name, "ip", client_ip(request))]
        if user_id:
            keys.append((name, "user", user_id))
        _check(keys, limit, seconds)
    return Depends(dependency)
