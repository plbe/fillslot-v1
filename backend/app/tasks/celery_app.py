from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery("fillslot", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_always_eager=settings.celery_task_always_eager,
    task_eager_propagates=settings.celery_task_always_eager,
    beat_schedule={
        "send-due-reminders-every-5-minutes": {
            "task": "reminder.send_due_reminders",
            "schedule": crontab(minute="*/5"),
        },
        "expire-offers-every-5-minutes": {
            "task": "offers.expire_offers",
            "schedule": crontab(minute="*/5"),
        },
        "retention-cleanup-daily": {
            "task": "cleanup.retention",
            "schedule": crontab(hour=3, minute=15),
        },
    },
)

# Ensure task decorators are imported/registered when Celery starts.
import app.tasks.cleanup_tasks  # noqa: E402,F401
import app.tasks.offer_tasks  # noqa: E402,F401
import app.tasks.reminder_tasks  # noqa: E402,F401
