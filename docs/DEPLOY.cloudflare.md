# Deploying to Cloudflare

Push to `master` -> Cloudflare builds the `Dockerfile` and deploys. GitHub Actions runs the tests
on the same push (it does not hold the deploy back).

    visitor -> Cloudflare Worker (deploy/worker.js) -> app container -> PlanetScale Postgres (pgvector)
                                                                     -> Google, Azure OpenAI

## One-time setup

1. **Database.** In the Cloudflare dashboard: Storage & databases -> Postgres & MySQL (Hyperdrive)
   -> create a **PlanetScale Postgres** database (billed by Cloudflare). Enable the `vector`
   extension. Add its **direct** connection string (port 5432, not the pooler: the app relies on
   per-connection settings) to `.env.prod` as `CLOUD_DATABASE_URL=...`
2. **Copy your data** (Docker running): `python scripts/copy_db_to_cloud.py`
3. **Cloudflare plan.** Containers need the Workers Paid plan.
4. **Sign in and install:** `npm install`, then `npx wrangler login`.
5. **Secrets:** `python scripts/push_secrets.py` (reads `.env.prod`).
   If it says the Worker does not exist, answer yes to create it.
6. **Free the domain.** In Cloudflare DNS delete the `docchat` CNAME that points at the tunnel,
   and close the two local windows. The site is offline until step 7 finishes.
7. **Connect GitHub.** Workers & Pages -> docchat -> Settings -> Builds -> Connect -> this repository.
   Production branch `master`, root directory `/`, build command empty, deploy command
   `npx wrangler deploy`. Turn off builds for other branches. Then push, or retry the build.
8. **Google Cloud Console:** the redirect URI `https://docchat.co-mate.tech/auth/google/callback`.

## Afterwards

- Change a setting: edit `.env.prod`, run `python scripts/push_secrets.py`, then redeploy.
- Logs: Workers & Pages -> docchat -> Logs.
- Admin: `UPDATE users SET role = 'admin' WHERE email = '...';` against the hosted database.
- The container sleeps after 20 minutes without traffic; the next visitor waits while it starts.
- Back up: check the backup schedule in PlanetScale.

## Cost

Billed by the time the container is awake (`standard-1`, 4 GiB), on top of the Workers Paid plan.
Left awake all month it costs several times the plan fee. Check current prices:
https://developers.cloudflare.com/containers/pricing/
