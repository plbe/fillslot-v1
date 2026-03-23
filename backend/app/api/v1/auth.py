from __future__ import annotations

import secrets

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from app.schemas.auth import AuthResponse, LoginRequest, MeResponse, PracticeSummary, RegisterRequest, UserSummary
from app.services.auth_service import (
    authenticate_user,
    build_access_token_for_user,
    create_refresh_token_for_user,
    register_practice_admin,
    revoke_refresh_token,
    rotate_refresh_token,
)

router = APIRouter()


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, response: Response, db: Session = Depends(get_db)) -> AuthResponse:
    try:
        user, practice = register_practice_admin(db, payload)
    except ValueError as err:
        if str(err) == "email_already_registered":
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
        if str(err) == "invalid_practice_name":
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Practice name is required")
        raise

    access_token = build_access_token_for_user(user)
    refresh_token = create_refresh_token_for_user(db=db, user_id=user.id)
    _set_auth_cookies(response=response, access_token=access_token, refresh_token=refresh_token)
    return AuthResponse(
        access_token=access_token,
        user=UserSummary(
            id=user.id,
            practice_id=user.practice_id,
            email=user.email,
            role=user.role.value,
            is_active=user.is_active,
        ),
        practice=PracticeSummary(
            id=practice.id,
            name=practice.name,
            subscription_status=practice.subscription_status,
        ),
    )


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)) -> AuthResponse:
    user = authenticate_user(db, payload.email, payload.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = build_access_token_for_user(user)
    refresh_token = create_refresh_token_for_user(db=db, user_id=user.id)
    _set_auth_cookies(response=response, access_token=access_token, refresh_token=refresh_token)
    practice = user.practice
    if practice is None:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="User has no practice assigned")

    return AuthResponse(
        access_token=access_token,
        user=UserSummary(
            id=user.id,
            practice_id=user.practice_id,
            email=user.email,
            role=user.role.value,
            is_active=user.is_active,
        ),
        practice=PracticeSummary(
            id=practice.id,
            name=practice.name,
            subscription_status=practice.subscription_status,
        ),
    )


@router.get("/me", response_model=MeResponse)
def me(current_user: User = Depends(get_current_user)) -> MeResponse:
    practice = current_user.practice
    if practice is None:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="User has no practice assigned")
    return MeResponse(
        user=UserSummary(
            id=current_user.id,
            practice_id=current_user.practice_id,
            email=current_user.email,
            role=current_user.role.value,
            is_active=current_user.is_active,
        ),
        practice=PracticeSummary(
            id=practice.id,
            name=practice.name,
            subscription_status=practice.subscription_status,
        ),
    )


@router.post("/refresh", response_model=AuthResponse)
def refresh_session(request: Request, response: Response, db: Session = Depends(get_db)) -> AuthResponse:
    refresh_token = request.cookies.get(settings.auth_refresh_cookie_name)
    if not refresh_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token missing")

    user, rotated_refresh = rotate_refresh_token(db=db, refresh_token=refresh_token)
    if user is None or not rotated_refresh:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token invalid")

    access_token = build_access_token_for_user(user)
    _set_auth_cookies(response=response, access_token=access_token, refresh_token=rotated_refresh)

    practice = user.practice
    if practice is None:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="User has no practice assigned")

    return AuthResponse(
        access_token=access_token,
        user=UserSummary(
            id=user.id,
            practice_id=user.practice_id,
            email=user.email,
            role=user.role.value,
            is_active=user.is_active,
        ),
        practice=PracticeSummary(
            id=practice.id,
            name=practice.name,
            subscription_status=practice.subscription_status,
        ),
    )


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)) -> dict:
    refresh_token = request.cookies.get(settings.auth_refresh_cookie_name)
    if refresh_token:
        revoke_refresh_token(db=db, refresh_token=refresh_token)
    _clear_auth_cookies(response)
    return {"message": "Logged out"}


def _set_auth_cookies(response: Response, *, access_token: str, refresh_token: str) -> None:
    csrf_token = secrets.token_urlsafe(32)
    same_site = settings.auth_cookie_samesite.lower()
    response.set_cookie(
        key=settings.auth_access_cookie_name,
        value=access_token,
        httponly=True,
        secure=settings.auth_cookie_secure,
        samesite=same_site,
        max_age=settings.access_token_expire_minutes * 60,
        domain=settings.auth_cookie_domain,
        path="/",
    )
    response.set_cookie(
        key=settings.auth_refresh_cookie_name,
        value=refresh_token,
        httponly=True,
        secure=settings.auth_cookie_secure,
        samesite=same_site,
        max_age=settings.refresh_token_expire_minutes * 60,
        domain=settings.auth_cookie_domain,
        path="/",
    )
    response.set_cookie(
        key=settings.csrf_cookie_name,
        value=csrf_token,
        httponly=False,
        secure=settings.auth_cookie_secure,
        samesite=same_site,
        max_age=settings.refresh_token_expire_minutes * 60,
        domain=settings.auth_cookie_domain,
        path="/",
    )


def _clear_auth_cookies(response: Response) -> None:
    for cookie_name in (
        settings.auth_access_cookie_name,
        settings.auth_refresh_cookie_name,
        settings.csrf_cookie_name,
    ):
        response.delete_cookie(
            key=cookie_name,
            domain=settings.auth_cookie_domain,
            path="/",
        )
