"""Writes usage_events, one row per model call."""
from pipeline.pricing import cost_usd
from pipeline.storage.pg_store import record_usage


def log_call(conn, user_id: str, kind: str, model: str, tokens_in: int = 0, tokens_out: int = 0, **details):
    """details: latency_ms, document_id, message_id, period_start.

    Never raises: failing to write the log must not lose the user's answer or document.
    """
    try:
        record_usage(conn, user_id, kind, model, tokens_in, tokens_out,
                     cost_usd(model, tokens_in, tokens_out), **details)
    except Exception as e:
        print("USAGE LOG FAILED:", kind, user_id, e)
