from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from app.core.observability import get_request_id


def enqueue_offer_generation(appointment_id: UUID) -> bool:
    try:
        from app.tasks.offer_tasks import generate_slot_offers_for_open_appointment

        headers = {
            "enqueued_at": datetime.now(timezone.utc).isoformat(),
        }
        request_id = get_request_id()
        if request_id:
            headers["x-request-id"] = request_id

        generate_slot_offers_for_open_appointment.apply_async(args=[str(appointment_id)], headers=headers)
        return True
    except Exception:
        return False
