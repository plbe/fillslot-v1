from __future__ import annotations

from celery import Task

from app.core.dlq import push_dead_letter
from app.core.database import SessionLocal
from app.services.offer_service import expire_offers as expire_offers_service
from app.services.retention_service import cleanup_old_records
from app.tasks.celery_app import celery_app
from app.tasks.task_runtime import log_task_event, task_correlation_context


@celery_app.task(
    bind=True,
    name="offers.expire_offers",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_jitter=True,
    retry_kwargs={"max_retries": 3},
)
def expire_offers(self: Task) -> dict[str, int]:
    db = SessionLocal()
    try:
        with task_correlation_context(self):
            log_task_event(
                task_name=self.name,
                event="started",
                extra_fields={"attempt": int(getattr(self.request, "retries", 0))},
            )
            updated = expire_offers_service(db=db)
            payload = {"expired_count": updated}
            log_task_event(task_name=self.name, event="succeeded", extra_fields=payload)
            return payload
    except Exception as err:
        with task_correlation_context(self):
            retries = int(getattr(self.request, "retries", 0))
            log_task_event(task_name=self.name, event="failed", extra_fields={"attempt": retries, "error": str(err)})
            headers = getattr(self.request, "headers", None) if getattr(self, "request", None) else None
            request_id = headers.get("x-request-id") if isinstance(headers, dict) else None
        push_dead_letter(
            task_name="offers.expire_offers",
            payload={},
            error=str(err),
            request_id=request_id,
            task_id=str(getattr(self.request, "id", "") or ""),
            attempt=retries,
        )
        raise
    finally:
        db.close()


@celery_app.task(
    bind=True,
    name="cleanup.retention",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_jitter=True,
    retry_kwargs={"max_retries": 3},
)
def cleanup_retention(self: Task) -> dict[str, int]:
    db = SessionLocal()
    try:
        with task_correlation_context(self):
            log_task_event(
                task_name=self.name,
                event="started",
                extra_fields={"attempt": int(getattr(self.request, "retries", 0))},
            )
            result = cleanup_old_records(db=db)
            payload = {
                "reminders_deleted": result.reminders_deleted,
                "offers_deleted": result.offers_deleted,
                "audit_logs_deleted": result.audit_logs_deleted,
                "refresh_tokens_deleted": result.refresh_tokens_deleted,
            }
            log_task_event(task_name=self.name, event="succeeded", extra_fields=payload)
            return payload
    except Exception as err:
        with task_correlation_context(self):
            retries = int(getattr(self.request, "retries", 0))
            log_task_event(task_name=self.name, event="failed", extra_fields={"attempt": retries, "error": str(err)})
            headers = getattr(self.request, "headers", None) if getattr(self, "request", None) else None
            request_id = headers.get("x-request-id") if isinstance(headers, dict) else None
        push_dead_letter(
            task_name="cleanup.retention",
            payload={},
            error=str(err),
            request_id=request_id,
            task_id=str(getattr(self.request, "id", "") or ""),
            attempt=retries,
        )
        raise
    finally:
        db.close()
