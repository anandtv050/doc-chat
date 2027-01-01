# Deploying docchat

One Docker image (web app and API) on Render's free plan, with Neon Postgres and Neon Object Storage.

    visitor -> https://docchat.co-mate.tech -> Render (FastAPI + built React app) -> Neon (database and files), Azure OpenAI, Google

## Environment variables

Enter these in the Render dashboard. Never commit a value: the repository is public.

| Name | Value |
|---|---|
| `DATABASE_URL` | Neon's **pooled** connection string, with `sslmode=require` |
| `FRONTEND_URL` | `https://docchat.co-mate.tech` (no trailing slash) |
| `GOOGLE_REDIRECT_URI` | `https://docchat.co-mate.tech/auth/google/callback` |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | From Google Cloud Console |
| `JWT_SECRET` | A new long random string, not the development one: `python -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_CHAT_DEPLOYMENT`, `OPENAI_API_VERSION` | The same as in development |
| `AWS_ENDPOINT_URL_S3`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` | Issued by Neon Object Storage |
| `S3_BUCKET` | The bucket's name, for example `docchat` |

`render.yaml` already sets `APP_ENV=prod` and `INGEST_TIMEOUT_SECONDS=900`.

Optional, with their defaults: `TOP_K` (3), `MIN_SIMILARITY` (0.45), `CHUNK_SIZE` (700),
`CHUNK_OVERLAP` (100), `JWT_EXPIRE_HOURS` (168). If your local `.env` uses other values, add them
in Render too.

## Steps

### 1. Neon
1. Create a project in **AWS US East (Ohio)**, next to the Render service.
2. Copy the **pooled** connection string (the host contains `-pooler`).

The app creates its tables, extensions and roles when it starts. The database starts empty:
accounts and documents from your PC are not copied.

### 2. Neon Object Storage
1. In the same Neon project and branch as the database, open Object Storage and create a bucket
   (for example `docchat`). Keep it **private**: the app hands files out itself.
2. Create credentials with read and write access and note the four `AWS_*` values Neon shows
   (or run `neon env pull`, which writes them to a local env file; do not commit it).

The endpoint and credentials belong to that branch.
Docs: https://neon.com/docs/storage/get-started

### 3. Render
1. Push this repository to GitHub.
2. Render -> New -> Blueprint -> choose the repository. It reads `render.yaml`.
3. Enter the variables above. The first build takes several minutes.
4. Check `https://<service>.onrender.com/health` returns `{"ok":true}`.

### 4. Domain (Cloudflare DNS)
1. Render -> the service -> Settings -> Custom Domains -> add `docchat.co-mate.tech`.
2. In Cloudflare DNS, delete the old `docchat` record (the tunnel's) and add a CNAME
   `docchat` -> `<service>.onrender.com`, set to **DNS only** (grey cloud). Rate limits rely on
   this: with the orange cloud every visitor would appear to come from a Cloudflare address.
3. Wait for Render to show the certificate as issued. Close the `go_live.ps1` windows if open.

### 5. Google sign-in
Google Cloud Console -> APIs & Services -> Credentials -> the OAuth client:
- Authorized JavaScript origin: `https://docchat.co-mate.tech`
- Authorized redirect URI: `https://docchat.co-mate.tech/auth/google/callback`

On the consent screen, publish the app, or only listed test users can sign in.

### 6. Keep-alive
`.github/workflows/keepalive.yml` pings `/health` every 10 minutes once it is on GitHub. Run it
once by hand (Actions -> keepalive -> Run workflow). GitHub may run it late, and it switches
schedules off after 60 days without repository activity.

## Afterwards

- Make yourself admin (Neon SQL editor): `UPDATE users SET role = 'admin' WHERE email = '...';`
- Logs: Render -> the service -> Logs.

## What the free plan means

- 0.1 CPU and 512 MB. Reading a 50-page PDF takes several minutes, and one PDF is read at a time.
- After a restart or a sleep, the first request waits about two minutes.
- A deploy or restart during reading leaves that document at "processing"; delete it and upload again.
- The disk is wiped on every restart. Without `AWS_ENDPOINT_URL_S3` and `S3_BUCKET`, uploads are lost.
- Free limits of Render and Neon change; check them on their sites.
