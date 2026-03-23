from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_practice_id
from app.core.database import get_db
from app.models.location import Location
from app.models.practice import Practice
from app.models.practice_setting import PracticeSetting
from app.models.provider import Provider

router = APIRouter()


class PracticeUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    reminder_timing_rule: str | None = Field(default=None, min_length=1, max_length=255)
    reminder_channel: str | None = Field(default=None, min_length=1, max_length=50)
    reminder_subject: str | None = Field(default=None, min_length=1, max_length=255)
    offer_subject: str | None = Field(default=None, min_length=1, max_length=255)


class LocationCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    address: str | None = None


class ProviderCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    specialty: str | None = None


@router.get("/me")
def get_practice(practice_id: UUID = Depends(get_current_practice_id), db: Session = Depends(get_db)) -> dict:
    practice = db.scalar(select(Practice).where(Practice.id == practice_id))
    if practice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Practice not found")
    settings = _get_or_create_settings(db=db, practice=practice)
    db.commit()

    return {
        "id": str(practice.id),
        "name": practice.name,
        "subscription_status": practice.subscription_status,
        "reminder_timing_options": {
            "rule": settings.reminder_timing_rule,
            "channel": settings.reminder_channel,
        },
        "email_template_preview": {
            "reminder_subject": settings.reminder_subject,
            "offer_subject": settings.offer_subject,
        },
        "created_at": practice.created_at,
        "updated_at": practice.updated_at,
    }


@router.patch("/me")
def update_practice(
    payload: PracticeUpdateRequest,
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    if payload.name is None and payload.reminder_timing_rule is None and payload.reminder_channel is None and payload.reminder_subject is None and payload.offer_subject is None:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="At least one field must be provided")

    practice = db.scalar(select(Practice).where(Practice.id == practice_id))
    if practice is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Practice not found")
    settings = _get_or_create_settings(db=db, practice=practice)

    if payload.name is not None:
        practice.name = payload.name.strip()
    if payload.reminder_timing_rule is not None:
        settings.reminder_timing_rule = payload.reminder_timing_rule.strip()
    if payload.reminder_channel is not None:
        normalized_channel = payload.reminder_channel.strip().lower()
        if normalized_channel != "email":
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Only email channel is supported")
        settings.reminder_channel = normalized_channel
    if payload.reminder_subject is not None:
        settings.reminder_subject = payload.reminder_subject.strip()
    if payload.offer_subject is not None:
        settings.offer_subject = payload.offer_subject.strip()

    db.add(practice)
    db.add(settings)
    db.commit()
    db.refresh(practice)
    db.refresh(settings)

    return {
        "id": str(practice.id),
        "name": practice.name,
        "subscription_status": practice.subscription_status,
        "reminder_timing_options": {
            "rule": settings.reminder_timing_rule,
            "channel": settings.reminder_channel,
        },
        "email_template_preview": {
            "reminder_subject": settings.reminder_subject,
            "offer_subject": settings.offer_subject,
        },
        "created_at": practice.created_at,
        "updated_at": practice.updated_at,
    }


@router.post("/locations", status_code=status.HTTP_201_CREATED)
def create_location(
    payload: LocationCreateRequest,
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    normalized_name = payload.name.strip()
    existing = db.scalar(
        select(Location).where(Location.practice_id == practice_id, func.lower(Location.name) == normalized_name.lower())
    )
    if existing is not None:
        return _serialize_location(existing)

    location = Location(practice_id=practice_id, name=normalized_name, address=payload.address)
    db.add(location)
    db.commit()
    db.refresh(location)
    return _serialize_location(location)


@router.get("/locations")
def list_locations(practice_id: UUID = Depends(get_current_practice_id), db: Session = Depends(get_db)) -> dict:
    locations = list(
        db.scalars(select(Location).where(Location.practice_id == practice_id).order_by(Location.name.asc())).all()
    )
    return {"items": [_serialize_location(item) for item in locations]}


@router.post("/providers", status_code=status.HTTP_201_CREATED)
def create_provider(
    payload: ProviderCreateRequest,
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    normalized_name = payload.name.strip()
    existing = db.scalar(
        select(Provider).where(Provider.practice_id == practice_id, func.lower(Provider.name) == normalized_name.lower())
    )
    if existing is not None:
        return _serialize_provider(existing)

    provider = Provider(practice_id=practice_id, name=normalized_name, specialty=payload.specialty)
    db.add(provider)
    db.commit()
    db.refresh(provider)
    return _serialize_provider(provider)


@router.get("/providers")
def list_providers(practice_id: UUID = Depends(get_current_practice_id), db: Session = Depends(get_db)) -> dict:
    providers = list(
        db.scalars(select(Provider).where(Provider.practice_id == practice_id).order_by(Provider.name.asc())).all()
    )
    return {"items": [_serialize_provider(item) for item in providers]}


def _serialize_location(location: Location) -> dict:
    return {
        "id": str(location.id),
        "practice_id": str(location.practice_id),
        "name": location.name,
        "address": location.address,
        "created_at": location.created_at,
        "updated_at": location.updated_at,
    }


def _serialize_provider(provider: Provider) -> dict:
    return {
        "id": str(provider.id),
        "practice_id": str(provider.practice_id),
        "name": provider.name,
        "specialty": provider.specialty,
        "created_at": provider.created_at,
        "updated_at": provider.updated_at,
    }


def _get_or_create_settings(db: Session, practice: Practice) -> PracticeSetting:
    settings = db.scalar(select(PracticeSetting).where(PracticeSetting.practice_id == practice.id))
    if settings is not None:
        return settings

    db.execute(
        insert(PracticeSetting)
        .values(
            practice_id=practice.id,
            reminder_subject=f"Erinnerung: Termin bei {practice.name}",
            offer_subject=f"Freier Termin bei {practice.name}",
        )
        .on_conflict_do_nothing(index_elements=[PracticeSetting.practice_id])
    )
    settings = db.scalar(select(PracticeSetting).where(PracticeSetting.practice_id == practice.id))
    if settings is None:  # pragma: no cover - defensive fallback for unexpected DB behavior
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to load practice settings")
    return settings
