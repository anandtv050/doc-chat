# Serves docchat at https://docchat.co-mate.tech from this PC, through a Cloudflare tunnel.
#
#   powershell -ExecutionPolicy Bypass -File scripts\go_live.ps1
#
# Opens two windows (the app and the tunnel). Close both to take the site offline.
# Needs: Docker running, and a one-time `cloudflared tunnel login` and `tunnel create docchat`.

$domain = "docchat.co-mate.tech"
$port = 8765   # separate from the dev server on 8000
$root = Split-Path $PSScriptRoot
$cloudflared = "${env:ProgramFiles(x86)}\cloudflared\cloudflared.exe"

if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
    Write-Error "Port $port is in use. Is the site already running?"
    exit 1
}

docker compose --project-directory $root up -d db
Push-Location "$root\frontend"
npm run build
$built = $LASTEXITCODE
Pop-Location
if ($built -ne 0) { Write-Error "The web app did not build."; exit 1 }

# These override .env for the processes started here only; .env is not changed.
$env:FRONTEND_URL = "https://$domain"
$env:GOOGLE_REDIRECT_URI = "https://$domain/auth/google/callback"
Start-Process powershell -WorkingDirectory $root -ArgumentList "-NoExit", "-Command",
    ".\venv\Scripts\python.exe -m uvicorn app.main:app --port $port"
Start-Process powershell -ArgumentList "-NoExit", "-Command",
    "& '$cloudflared' tunnel run --url http://127.0.0.1:$port docchat"
Remove-Item Env:FRONTEND_URL, Env:GOOGLE_REDIRECT_URI

Write-Host "Starting https://$domain (give it half a minute)."
