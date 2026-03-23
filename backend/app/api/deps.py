from __future__ import annotations

from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.database import get_db
from app.core.security import JWTError, decode_access_token
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def get_current_user(
    request: Request,
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    raw_token = token or request.cookies.get(settings.auth_access_cookie_name)
    if not raw_token:
        raise unauthorized

    try:
        payload = decode_access_token(raw_token)
        subject = payload.get("sub")
        user_id = UUID(subject)
    except (JWTError, ValueError, TypeError):
        raise unauthorized

    user = db.scalar(select(User).options(selectinload(User.practice)).where(User.id == user_id))
    if user is None or not user.is_active:
        raise unauthorized

    return user


def get_current_practice_id(current_user: User = Depends(get_current_user)) -> UUID:
    return current_user.practice_id
