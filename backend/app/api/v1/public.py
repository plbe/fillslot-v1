from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.offer_service import accept_offer_by_token, get_public_offer_by_token
from app.services.reminder_service import cancel_by_token, confirm_by_token, get_public_rsvp_by_token

router = APIRouter()


@router.get("/rsvp/{token}")
def get_rsvp(token: str, db: Session = Depends(get_db)) -> dict:
    rsvp = get_public_rsvp_by_token(db=db, token=token)
    if rsvp is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="RSVP token not found")

    return {
        "token": rsvp.token,
        "practice_name": rsvp.practice_name,
        "appointment_id": str(rsvp.appointment_id),
        "appointment_type": rsvp.appointment_type,
        "appointment_start": rsvp.appointment_start,
        "appointment_end": rsvp.appointment_end,
        "appointment_status": rsvp.appointment_status,
        "reminder_delivery_status": rsvp.reminder_delivery_status,
        "reminder_response_status": rsvp.reminder_response_status,
    }


@router.post("/rsvp/{token}/confirm")
def confirm_rsvp(token: str, db: Session = Depends(get_db)) -> dict:
    result = confirm_by_token(db=db, token=token)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="RSVP token not found")

    return {
        "token": result.token,
        "appointment_id": str(result.appointment_id),
        "appointment_status": result.appointment_status,
        "reminder_response_status": result.reminder_response_status,
    }


@router.post("/rsvp/{token}/cancel")
def cancel_rsvp(token: str, db: Session = Depends(get_db)) -> dict:
    result = cancel_by_token(db=db, token=token, trigger_offers=True)
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="RSVP token not found")
    if not result.offer_generation_triggered:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Offer generation queue is currently unavailable",
        )

    return {
        "token": result.token,
        "appointment_id": str(result.appointment_id),
        "appointment_status": result.appointment_status,
        "reminder_response_status": result.reminder_response_status,
        "offer_generation_triggered": result.offer_generation_triggered,
    }


@router.get("/offer/{token}")
def get_offer(token: str, db: Session = Depends(get_db)) -> dict:
    offer = get_public_offer_by_token(db=db, token=token)
    if offer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Offer token not found")

    return {
        "token": offer.token,
        "offer_id": str(offer.offer_id),
        "status": offer.status,
        "practice_name": offer.practice_name,
        "appointment_id": str(offer.appointment_id),
        "appointment_start": offer.appointment_start,
        "appointment_end": offer.appointment_end,
        "expires_at": offer.expires_at,
        "can_accept": offer.can_accept,
        "message": offer.message,
    }


@router.post("/offer/{token}/accept")
def accept_offer(token: str, db: Session = Depends(get_db)) -> dict:
    result = accept_offer_by_token(db=db, token=token)

    if result.status == "not_found":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=result.message)
    if result.status in {"expired", "already_taken", "unavailable"}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=result.message)

    return {
        "status": result.status,
        "message": result.message,
        "offer_id": str(result.offer_id) if result.offer_id else None,
        "appointment_id": str(result.appointment_id) if result.appointment_id else None,
    }
