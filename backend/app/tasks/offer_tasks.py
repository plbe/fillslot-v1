from __future__ import annotations

from celery import Task

from app.core.dlq import push_dead_letter
from app.core.database import SessionLocal
from app.core.task_idempotency import acquire_idempotency_key, release_idempotency_key
from app.tasks.task_runtime import log_task_event, task_correlation_context
from app.services.offer_service import OfferValidationError, generate_slot_offers_for_open_appointment as generate_offers_service
from app.tasks.celery_app import celery_app


@celery_app.task(
    bind=True,
    name="offers.generate_slot_offers_for_open_appointment",
    autoretry_for=(Exception,),
    dont_autoretry_for=(OfferValidationError,),
    retry_backoff=True,
    retry_jitter=True,
    retry_kwargs={"max_retries": 3},
)
def generate_slot_offers_for_open_appointment(self: Task, appointment_id: str) -> dict[str, int | str | None]:
    idempotency_key = f"fillslot:idempotency:offers:generate:{appointment_id}"
    if not acquire_idempotency_key(idempotency_key, ttl_seconds=120):
        log_task_event(
            task_name=self.name,
            event="idempotency_duplicate",
            extra_fields={"appointment_id": appointment_id},
        )
        return {
            "appointment_id": appointment_id,
            "offers_created": 0,
            "reason": "idempotency_duplicate",
        }

    db = SessionLocal()
    try:
        with task_correlation_context(self):
            log_task_event(
                task_name=self.name,
                event="started",
                extra_fields={"appointment_id": appointment_id, "attempt": int(getattr(self.request, "retries", 0))},
            )
            result = generate_offers_service(db=db, appointment_id=appointment_id)
            payload = {
                "appointment_id": str(result.appointment_id),
                "offers_created": result.offers_created,
                "reason": result.reason,
            }
            log_task_event(task_name=self.name, event="succeeded", extra_fields=payload)
            return payload
    except OfferValidationError as err:
        with task_correlation_context(self):
            log_task_event(
                task_name=self.name,
                event="validation_failed",
                extra_fields={"appointment_id": appointment_id, "reason": str(err)},
            )
        return {
            "appointment_id": appointment_id,
            "offers_created": 0,
            "reason": str(err),
        }
    except Exception as err:
        release_idempotency_key(idempotency_key)
        with task_correlation_context(self):
            retries = int(getattr(self.request, "retries", 0))
            log_task_event(
                task_name=self.name,
                event="failed",
                extra_fields={"appointment_id": appointment_id, "attempt": retries, "error": str(err)},
            )
            headers = getattr(self.request, "headers", None) if getattr(self, "request", None) else None
            request_id = headers.get("x-request-id") if isinstance(headers, dict) else None
        push_dead_letter(
            task_name="offers.generate_slot_offers_for_open_appointment",
            payload={"appointment_id": appointment_id},
            error=str(err),
            request_id=request_id,
            task_id=str(getattr(self.request, "id", "") or ""),
            attempt=retries,
        )
        raise
    finally:
        db.close()
