from pipeline.storage.pg_store import act_as_admin, act_as_app, get_conn


def get_db():
    """For user requests: restricted by Row Level Security. current_user_id says who the user is."""
    conn = get_conn()
    try:
        act_as_app(conn)
        yield conn
    finally:
        conn.close()


def get_admin_db():
    """For /api/3eye only (behind require_admin): every user's rows."""
    conn = get_conn()
    try:
        act_as_admin(conn)
        yield conn
    finally:
        conn.close()
