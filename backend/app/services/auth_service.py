from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.security import create_access_token, generate_refresh_token, hash_password, hash_refresh_token, verify_password
from app.models.practice import Practice
from app.models.refresh_token import RefreshToken
from app.models.user import User, UserRole
from app.schemas.auth import RegisterRequest


def register_practice_admin(db: Session, payload: RegisterRequest) -> tuple[User, Practice]:
    normalized_email = payload.email.strip().lower()
    practice_name = payload.practice_name.strip()
    if not practice_name:
        raise ValueError("invalid_practice_name")

    existing_user = db.scalar(select(User).where(func.lower(User.email) == normalized_email))
    if existing_user is not None:
        raise ValueError("email_already_registered")

    practice = Practice(name=practice_name)
    user = User(
        practice=practice,
        email=normalized_email,
        password_hash=hash_password(payload.password),
        role=UserRole.admin,
        is_active=True,
    )

    db.add(practice)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise ValueError("email_already_registered")
    db.refresh(practice)
    db.refresh(user)

    return user, practice


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    normalized_email = email.strip().lower()
    user = db.scalar(select(User).options(selectinload(User.practice)).where(func.lower(User.email) == normalized_email))
    if user is None:
        return None
    if not user.is_active:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def build_access_token_for_user(user: User) -> str:
    return create_access_token(str(user.id))


def create_refresh_token_for_user(db: Session, user_id: UUID) -> str:
    token, token_hash = generate_refresh_token()
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.refresh_token_expire_minutes)
    db.add(
        RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            revoked_at=None,
        )
    )
    db.commit()
    return token


def rotate_refresh_token(db: Session, refresh_token: str) -> tuple[User | None, str | None]:
    now = datetime.now(timezone.utc)
    token_hash = hash_refresh_token(refresh_token)
    token_row = db.scalar(
        select(RefreshToken)
        .where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
        )
        .with_for_update()
    )
    if token_row is None:
        return None, None
    if token_row.expires_at <= now:
        token_row.revoked_at = now
        db.commit()
        return None, None

    user = db.scalar(select(User).options(selectinload(User.practice)).where(User.id == token_row.user_id))
    if user is None or not user.is_active:
        token_row.revoked_at = now
        db.commit()
        return None, None

    token_row.revoked_at = now
    new_refresh_token = create_refresh_token_for_user(db=db, user_id=user.id)
    return user, new_refresh_token


def revoke_refresh_token(db: Session, refresh_token: str) -> bool:
    token_hash = hash_refresh_token(refresh_token)
    now = datetime.now(timezone.utc)
    token_row = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
        )
    )
    if token_row is None:
        return False
    token_row.revoked_at = now
    db.commit()
    return True
