from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_practice_id
from app.core.database import get_db
from app.services.dashboard_service import get_dashboard_metrics, get_dashboard_today

router = APIRouter()


@router.get("/metrics")
def metrics(practice_id: UUID = Depends(get_current_practice_id), db: Session = Depends(get_db)) -> dict:
    result = get_dashboard_metrics(db=db, practice_id=practice_id)
    return {
        "appointments_today": result.appointments_today,
        "confirmed_today": result.confirmed_today,
        "unconfirmed_upcoming": result.unconfirmed_upcoming,
        "cancelled_count": result.cancelled_count,
        "open_slots_count": result.open_slots_count,
        "rebooked_count": result.rebooked_count,
        "no_show_rate": result.no_show_rate,
        "confirmation_rate": result.confirmation_rate,
    }


@router.get("/today")
def today(practice_id: UUID = Depends(get_current_practice_id), db: Session = Depends(get_db)) -> dict:
    result = get_dashboard_today(db=db, practice_id=practice_id)
    return {
        "appointments_today": result.appointments_today,
        "open_slots": result.open_slots,
        "unconfirmed_upcoming": result.unconfirmed_upcoming,
    }
