from __future__ import annotations

from pydantic import BaseModel


class OfferGenerateResponse(BaseModel):
    appointment_id: str
    offers_created: int
    reason: str | None = None
