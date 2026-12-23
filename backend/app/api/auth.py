from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.auth import UserRegister, UserResponse
from app.services.auth_service import register_user

import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.security import create_access_token, decode_access_token
from app.database.models.user import User
from app.schemas.auth import UserLogin, TokenResponse
from app.services.auth_service import authenticate_user

from datetime import datetime, timezone

from sqlalchemy import select

from fastapi import Request

from app.database.models.refresh_token import RefreshToken
from app.core.security import (
    create_refresh_token,
    hash_refresh_token,
    get_refresh_token_expiry,
)
from app.schemas.auth import RefreshRequest, LogoutRequest

from app.schemas.auth import GoogleLoginRequest
from app.services.auth_service import authenticate_google_user

from fastapi import Response, Cookie
from app.core.cookies import set_refresh_cookie

from app.core.cookies import (
    set_refresh_cookie,
    clear_refresh_cookie,
    verify_request_origin,
)
router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):

    try:
        user = register_user(db, user_data)
        return user

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    

security = HTTPBearer()


@router.post("/login", response_model=TokenResponse)
def login(
    user_data: UserLogin,
    response: Response,
    db: Session = Depends(get_db),
):
    user = authenticate_user(
        db,
        str(user_data.email),
        user_data.password,
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    access_token = create_access_token(user.id)
    raw_refresh_token = create_refresh_token()

    refresh_record = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(raw_refresh_token),
        expires_at=get_refresh_token_expiry(),
    )

    db.add(refresh_record)
    db.commit()

    set_refresh_cookie(response, raw_refresh_token)

    return {
        "access_token": access_token,
        "token_type": "bearer",
    }

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    token = credentials.credentials

    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.get(User, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user



@router.post("/refresh", response_model=TokenResponse)
def refresh_access_token(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    refresh_token: str | None = Cookie(
        default=None,
        alias="placementpilot_refresh",
    ),
):
    verify_request_origin(request)

    if not refresh_token:
        raise HTTPException(
            status_code=401,
            detail="Refresh token missing",
        )

    token_hash = hash_refresh_token(refresh_token)

    refresh_record = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .with_for_update()
    )

    now = datetime.now(timezone.utc)

    if (
        not refresh_record
        or refresh_record.revoked_at is not None
        or refresh_record.expires_at <= now
    ):
        clear_refresh_cookie(response)
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token",
        )

    refresh_record.revoked_at = now

    new_access_token = create_access_token(refresh_record.user_id)
    new_refresh_token = create_refresh_token()

    new_record = RefreshToken(
        user_id=refresh_record.user_id,
        token_hash=hash_refresh_token(new_refresh_token),
        expires_at=get_refresh_token_expiry(),
    )

    db.add(new_record)
    db.commit()

    set_refresh_cookie(response, new_refresh_token)

    return {
        "access_token": new_access_token,
        "token_type": "bearer",
    }



@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    refresh_token: str | None = Cookie(
        default=None,
        alias="placementpilot_refresh",
    ),
):
    verify_request_origin(request)

    if refresh_token:
        token_hash = hash_refresh_token(refresh_token)

        refresh_record = db.scalar(
            select(RefreshToken).where(
                RefreshToken.token_hash == token_hash
            )
        )

        if refresh_record and refresh_record.revoked_at is None:
            refresh_record.revoked_at = datetime.now(timezone.utc)
            db.commit()

    clear_refresh_cookie(response)

    return {"message": "Logged out successfully"}


@router.post("/google", response_model=TokenResponse)
def google_login(
    request: GoogleLoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    try:
        user = authenticate_google_user(db, request.credential)

        # Generate tokens
        access_token = create_access_token(user.id)
        raw_refresh_token = create_refresh_token()

        # Store hashed refresh token in database
        refresh_record = RefreshToken(
            user_id=user.id,
            token_hash=hash_refresh_token(raw_refresh_token),
            expires_at=get_refresh_token_expiry(),
        )

        db.add(refresh_record)
        db.commit()

        # Store refresh token in HTTP-only cookie
        set_refresh_cookie(response, raw_refresh_token)

        # Return only access token
        return {
            "access_token": access_token,
            "token_type": "bearer",
        }

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )
