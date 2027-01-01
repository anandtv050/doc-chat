import os

from dotenv import load_dotenv

load_dotenv()

IS_PROD = os.getenv("APP_ENV", "").strip().lower() == "prod"

GOOGLE_CLIENT_ID = os.environ["GOOGLE_CLIENT_ID"]
GOOGLE_CLIENT_SECRET = os.environ["GOOGLE_CLIENT_SECRET"]
GOOGLE_REDIRECT_URI = os.environ["GOOGLE_REDIRECT_URI"]
# Where the web app lives. The browser is sent here after Google login.
FRONTEND_URL = (os.getenv("FRONTEND_URL") or "http://localhost:5173").rstrip("/")
# The login cookie is HTTPS-only in production, and whenever the app is served over HTTPS.
COOKIE_SECURE = IS_PROD or FRONTEND_URL.startswith("https://")
JWT_SECRET = os.environ["JWT_SECRET"]
JWT_EXPIRE_HOURS = int((os.getenv("JWT_EXPIRE_HOURS") or "168"))