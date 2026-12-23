
import os

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2 import id_token

load_dotenv()

GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")


def verify_google_id_token(token: str) -> dict:
    if not GOOGLE_CLIENT_ID:
        raise RuntimeError("GOOGLE_CLIENT_ID is missing")

    try:
        user_info = id_token.verify_oauth2_token(
            token,
            Request(),
            GOOGLE_CLIENT_ID,
        )
    except ValueError:
        raise ValueError("Invalid Google ID token")

    if user_info.get("iss") not in (
        "accounts.google.com",
        "https://accounts.google.com",
    ):
        raise ValueError("Invalid Google token issuer")

    if not user_info.get("email_verified"):
        raise ValueError("Google email is not verified")

    if not user_info.get("sub") or not user_info.get("email"):
        raise ValueError("Google account information is incomplete")

    return user_info
