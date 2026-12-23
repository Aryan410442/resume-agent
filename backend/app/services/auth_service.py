from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.models.user import User
from app.core.security import hash_password
from app.schemas.auth import UserRegister

from sqlalchemy.exc import IntegrityError
from app.services.google_auth_service import verify_google_id_token

def register_user(
    db: Session,
    user_data: UserRegister
):

    # Check whether the email already exists
    existing_user = db.scalar(
        select(User).where(
            User.email == str(user_data.email)
        )
    )

    if existing_user:
        raise ValueError("Email is already registered")

    # Hash the password
    hashed_password = hash_password(
        user_data.password
    )

    # Create the user
    new_user = User(
        email=str(user_data.email),
        password_hash=hashed_password
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user

    except IntegrityError:
        db.rollback()
        raise ValueError("Email is already registered")

    except Exception:
        db.rollback()
        raise


from app.core.security import verify_password

def authenticate_user(db: Session, email: str, password: str):
    user = db.scalar(
        select(User).where(User.email == email)
    )

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user


def authenticate_google_user(db: Session, credential: str):
    user_info = verify_google_id_token(credential)

    google_id = user_info["sub"]
    email = user_info["email"].lower()

    # First, identify the user by Google's stable account ID.
    user = db.scalar(
        select(User).where(User.google_id == google_id)
    )

    if user:
        return user

    # Do not silently link a Google account to an existing
    # email/password account. Account linking needs its own
    # authenticated flow.
    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise ValueError(
            "An account with this email already exists. "
            "Sign in using your existing method first."
        )

    new_user = User(
        email=email,
        google_id=google_id,
        password_hash=None,
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except IntegrityError:
        db.rollback()

        # Another concurrent request may have created this account.
        user = db.scalar(
            select(User).where(User.google_id == google_id)
        )

        if user:
            return user

        raise ValueError("Could not create Google account")
