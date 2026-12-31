"""Writes usage_events, one row per model call."""
import logging

from pipeline.pricing import cost_usd
from pipeline.storage.pg_store import record_usage

log = logging.getLogger("docchat.usage")


def log_call(conn, user_id: str, kind: str, model: str, tokens_in: int = 0, tokens_out: int = 0, **details):
    """details: latency_ms, document_id, message_id, period_start.

    Never raises: failing to write the log must not lose the user's answer or document.
    """
    try:
        record_usage(conn, user_id, kind, model, tokens_in, tokens_out,
                     cost_usd(model, tokens_in, tokens_out), **details)
    except Exception as e:
        log.warning("kind=%s user=%s usage_not_logged error=%s", kind, user_id, type(e).__name__)


def log_failure(conn, user_id: str, kind: str, model: str, error: Exception, **details):
    """A model call that failed or timed out. Tokens and cost are unknown, so 0. Never raises."""
    try:
        record_usage(conn, user_id, kind, model, 0, 0, 0,
                     error=f"{type(error).__name__}: {error}"[:500], **details)
    except Exception as e:
        log.warning("kind=%s user=%s usage_not_logged error=%s", kind, user_id, type(e).__name__)
