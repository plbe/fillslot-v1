from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    practice_name: str = Field(min_length=1, max_length=255)
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=8, max_length=128)


class UserSummary(BaseModel):
    id: UUID
    practice_id: UUID
    email: str
    role: str
    is_active: bool


class PracticeSummary(BaseModel):
    id: UUID
    name: str
    subscription_status: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserSummary
    practice: PracticeSummary


class MeResponse(BaseModel):
    user: UserSummary
    practice: PracticeSummary
