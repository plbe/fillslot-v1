from __future__ import annotations

from celery import Task

from app.core.dlq import push_dead_letter
from app.core.database import SessionLocal
from app.core.task_idempotency import acquire_idempotency_key, release_idempotency_key
from app.services.reminder_service import send_due_reminders as send_due_reminders_service
from app.tasks.celery_app import celery_app
from app.tasks.task_runtime import log_task_event, task_correlation_context


@celery_app.task(
    bind=True,
    name="reminder.send_due_reminders",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_jitter=True,
    retry_kwargs={"max_retries": 3},
)
def send_due_reminders(self: Task) -> dict[str, int]:
    idempotency_key = "fillslot:idempotency:reminder:send_due"
    if not acquire_idempotency_key(idempotency_key, ttl_seconds=90):
        log_task_event(task_name=self.name, event="idempotency_duplicate")
        return {"processed": 0, "sent": 0, "failed": 0}

    db = SessionLocal()
    try:
        with task_correlation_context(self):
            log_task_event(
                task_name=self.name,
                event="started",
                extra_fields={"attempt": int(getattr(self.request, "retries", 0))},
            )
            result = send_due_reminders_service(db=db)
            payload = {
                "processed": result.processed,
                "sent": result.sent,
                "failed": result.failed,
            }
            log_task_event(task_name=self.name, event="succeeded", extra_fields=payload)
            return payload
    except Exception as err:
        release_idempotency_key(idempotency_key)
        with task_correlation_context(self):
            retries = int(getattr(self.request, "retries", 0))
            log_task_event(task_name=self.name, event="failed", extra_fields={"attempt": retries, "error": str(err)})
            headers = getattr(self.request, "headers", None) if getattr(self, "request", None) else None
            request_id = headers.get("x-request-id") if isinstance(headers, dict) else None
        push_dead_letter(
            task_name="reminder.send_due_reminders",
            payload={},
            error=str(err),
            request_id=request_id,
            task_id=str(getattr(self.request, "id", "") or ""),
            attempt=retries,
        )
        raise
    finally:
        db.close()
