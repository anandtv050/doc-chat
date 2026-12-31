# Serves docchat at https://docchat.co-mate.tech from this PC, through a Cloudflare tunnel.
#
#   powershell -ExecutionPolicy Bypass -File scripts\go_live.ps1
#
# Opens two windows (the app and the tunnel). Close both to take the site offline.
# Needs: Docker running, and a one-time `cloudflared tunnel login` and `tunnel create docchat`.
#
# The live site has its own settings (.env.prod, not in git) and its own database (docchat_prod),
# so development cannot change its data. Uploaded PDFs share data/uploads under random names.

$domain = "docchat.co-mate.tech"
$port = 8765   # separate from the dev server on 8000
$root = Split-Path $PSScriptRoot
$cloudflared = "${env:ProgramFiles(x86)}\cloudflared\cloudflared.exe"

if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
    Write-Error "Port $port is in use. Is the site already running?"
    exit 1
}

if (-not (Test-Path "$root\.env.prod")) { Write-Error "Copy .env to .env.prod first."; exit 1 }
docker compose --project-directory $root up -d db
Push-Location "$root\frontend"
npm run build
$built = $LASTEXITCODE
Pop-Location
if ($built -ne 0) { Write-Error "The web app did not build."; exit 1 }

# These override .env.prod for the processes started here only; no file is changed.
# The login is the local Docker one from docker-compose.yml.
$env:DATABASE_URL = "postgresql://docchat:docchat@localhost:5435/docchat_prod"
$env:FRONTEND_URL = "https://$domain"
$env:GOOGLE_REDIRECT_URI = "https://$domain/auth/google/callback"
Start-Process powershell -WorkingDirectory $root -ArgumentList "-NoExit", "-Command",
    ".\venv\Scripts\python.exe -m uvicorn app.main:app --port $port --env-file .env.prod"
Start-Process powershell -ArgumentList "-NoExit", "-Command",
    "& '$cloudflared' tunnel run --url http://127.0.0.1:$port docchat"
Remove-Item Env:DATABASE_URL, Env:FRONTEND_URL, Env:GOOGLE_REDIRECT_URI

Write-Host "Starting https://$domain (give it half a minute)."
