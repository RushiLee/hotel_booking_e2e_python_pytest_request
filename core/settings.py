import os

from dotenv import load_dotenv

load_dotenv()

ENVIRONMENTS = {
    "demo": "https://automationintesting.online",
    "local": "http://localhost:3003",
}

# demo login from the app's README, not a real account
ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "password")

API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))
UI_TIMEOUT_MS = int(os.getenv("UI_TIMEOUT_MS", "15000"))


def get_base_url(env=None):
    # --env wins, then BASE_URL from .env, then the demo site
    if env:
        return ENVIRONMENTS[env]
    return os.getenv("BASE_URL", ENVIRONMENTS["demo"]).rstrip("/")
