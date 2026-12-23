
import os
from fastapi import Response
from dotenv import load_dotenv

load_dotenv()

COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
COOKIE_SAMESITE = os.getenv("COOKIE_SAMESITE", "lax").lower()
REFRESH_COOKIE_NAME = "placementpilot_refresh"

if COOKIE_SAMESITE not in ("lax", "strict", "none"):
    raise RuntimeError("Invalid COOKIE_SAMESITE value")

if COOKIE_SAMESITE == "none" and not COOKIE_SECURE:
    raise RuntimeError("SameSite=None requires Secure cookies")


def set_refresh_cookie(response: Response, token: str):
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
        max_age=7 * 24 * 60 * 60,
        path="/api/auth",
    )


def clear_refresh_cookie(response: Response):
    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        path="/api/auth",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite=COOKIE_SAMESITE,
    )

from fastapi import Request, HTTPException, status

FRONTEND_URL = os.getenv("FRONTEND_URL")

def verify_request_origin(request: Request):
    origin = request.headers.get("origin")

    if not FRONTEND_URL or origin != FRONTEND_URL:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid request origin",
        )