# docchat security

## What protects what

| Risk | Protection | Where |
|---|---|---|
| One user reading another's data | Row Level Security; every query also filters by user | `pipeline/storage/schema.sql` section 13 |
| Instructions hidden in a document | Tagged and escaped excerpts, fixed rules, hidden text dropped, citations checked | `pipeline/generation/safety.py`, `pipeline/ingestion/` |
| Script or data leaks through answers | Answers are plain text; Content-Security-Policy | `app/core/web_security.py` |
| Malicious uploads | Magic bytes, size and page limits, no encrypted files, parser in its own process | `pipeline/ingestion/sandbox.py` |
| Abuse | Rate limits per address and per user; plan limits | `app/core/rate_limit.py` |
| Forged requests | `Origin` must match `FRONTEND_URL` for cookie requests; HttpOnly SameSite=Lax cookie | `app/core/web_security.py` |

Tests: `python -m unittest discover -s tests`. Injection eval (real model calls): `python eval/run_injection.py`.

## Database roles

Requests run as `docchat_app` (own rows only) and the admin panel as `docchat_admin` (all rows).
The login in `DATABASE_URL` owns the tables and switches role with `SET ROLE`. This catches mistakes
in our queries. It does **not** contain SQL injection, which could switch back: keep every value
parameterised. The role and `app.user_id` are set inside each transaction (`ScopedConnection` in
`pipeline/storage/pg_store.py`), so a transaction pooler cannot carry them to another request.
Never use a session-wide `SET`.

## Analytics

Microsoft Clarity records how pages are used. Documents must never be in a recording: any element
that can show document text, a question, an answer, a file name or a name or email needs
`data-clarity-mask="true"` (the whole of `/pdf` and the panel are masked). Keep document text out of
`title` and other attributes, and set the project's masking to **Strict** in the Clarity dashboard.
Clarity is never loaded on `/3eye`, and consent is always sent as denied, so it sets no cookies.

## Before deploying

- Set `FRONTEND_URL` to the public HTTPS address. It turns on `Secure` cookies and HSTS, and it is
  the only origin that may make changes.
- `APP_ENV=prod` turns off `/docs` and `/openapi.json`, lets search engines index only the public
  pages (`app/core/pages.py`), loads Microsoft Clarity on those and on `/pdf`, requires
  our `Origin` on every change, and takes the visitor's address from `CF-Connecting-IP`. That
  header can only be trusted behind Render or Cloudflare.
- The database login needs `CREATEROLE` (or create the two roles by hand first).
- Use a new `JWT_SECRET` and database password; do not reuse development values.

## Known limits

- Rate limits are kept in memory, per server process.
- Sign-out clears the cookie but does not revoke the token, which lasts up to 7 days.
  Blocking a user takes effect at once.
- The parser process has a time limit but no memory limit: set one on the host or container.
- A request body is not capped before it is read: an oversized upload is refused only after it has
  been written to the temporary disk.
- A hidden-text check cannot catch text that is visible but easy to miss, or covered in a way that
  leaves contrast. Treat the model's answer as untrusted whatever was dropped.
- Azure's content filter can refuse a whole request when a document contains injection wording.
- Unexpected errors are logged with a traceback by the server, which may quote a database value.
- `scripts/` are development tools and do print document text.

## Rules for MCP tools and actions (not built yet)

1. Text from a document, or a model reply based on it, can never trigger a tool by itself.
2. Every action that sends, deletes or changes data needs the user's explicit confirmation in the UI,
   showing exactly what will happen.
3. Each tool gets a token with the least privilege it needs, scoped to the signed-in user.
