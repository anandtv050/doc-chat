"""Small helpers for the admin queries: rows come back as dicts."""
from psycopg.rows import dict_row

PAGE_SIZE = 50


def rows(conn, sql: str, params=None) -> list[dict]:
    with conn.cursor(row_factory=dict_row) as cur:
        return cur.execute(sql, params).fetchall()


def one(conn, sql: str, params=None) -> dict | None:
    found = rows(conn, sql, params)
    return found[0] if found else None


def paged(found: list[dict]) -> dict:
    """For queries that select `count(*) OVER() AS total`."""
    total = found[0]["total"] if found else 0
    return {"rows": [{k: v for k, v in row.items() if k != "total"} for row in found],
            "total": total, "page_size": PAGE_SIZE}
