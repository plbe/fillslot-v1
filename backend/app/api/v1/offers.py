from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_practice_id
from app.core.database import get_db
from app.services.offer_service import (
    OfferValidationError,
    generate_slot_offers_for_open_appointment,
    get_offer_for_practice,
    list_offers_for_practice,
)

router = APIRouter()


@router.post("/generate/{appointment_id}")
def generate_offers(
    appointment_id: str,
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    try:
        result = generate_slot_offers_for_open_appointment(db=db, appointment_id=appointment_id, practice_id=practice_id)
    except OfferValidationError as err:
        reason = str(err)
        if reason == "appointment_not_found":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")
        if reason == "invalid_appointment_id":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid appointment_id")
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=reason)

    return {
        "appointment_id": str(result.appointment_id),
        "offers_created": result.offers_created,
        "reason": result.reason,
    }


@router.get("")
def list_offers(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    offers = list_offers_for_practice(db=db, practice_id=practice_id, limit=limit, offset=offset)
    return {"items": [_serialize_offer(offer) for offer in offers]}


@router.get("/{offer_id}")
def get_offer(offer_id: str, practice_id: UUID = Depends(get_current_practice_id), db: Session = Depends(get_db)) -> dict:
    try:
        offer_uuid = UUID(offer_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid offer_id")

    offer = get_offer_for_practice(db=db, practice_id=practice_id, offer_id=offer_uuid)
    if offer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found")

    return _serialize_offer(offer)


def _serialize_offer(offer) -> dict:
    appointment = offer.appointment
    waitlist_entry = offer.waitlist_entry
    waitlist_patient = waitlist_entry.patient if waitlist_entry is not None else None
    appointment_patient = appointment.patient if appointment is not None else None

    def _patient_name(patient) -> str | None:
        if patient is None:
            return None
        return " ".join(part for part in [patient.first_name, patient.last_name] if part).strip() or None

    return {
        "id": str(offer.id),
        "appointment_id": str(offer.appointment_id),
        "appointment_start": appointment.start_time if appointment is not None else None,
        "appointment_status": appointment.status.value if appointment is not None else None,
        "current_appointment_patient": _patient_name(appointment_patient),
        "waitlist_entry_id": str(offer.waitlist_entry_id),
        "waitlist_patient": _patient_name(waitlist_patient),
        "token": offer.token,
        "status": offer.status.value,
        "sent_at": offer.sent_at,
        "expires_at": offer.expires_at,
        "accepted_at": offer.accepted_at,
        "created_at": offer.created_at,
        "updated_at": offer.updated_at,
    }
