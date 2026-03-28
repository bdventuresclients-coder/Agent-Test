from celery import Celery
from celery.schedules import crontab
from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "leadflow",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "app.tasks.sequence_runner",
        "app.tasks.inbox_poller",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        # Run due sequence steps every 5 minutes
        "run-sequence-steps": {
            "task": "app.tasks.sequence_runner.run_due_steps",
            "schedule": crontab(minute="*/5"),
        },
        # Poll inboxes for new replies every 10 minutes
        "poll-inboxes": {
            "task": "app.tasks.inbox_poller.poll_all_inboxes",
            "schedule": crontab(minute="*/10"),
        },
        # Reset daily send counters at midnight UTC
        "reset-daily-limits": {
            "task": "app.tasks.sequence_runner.reset_daily_limits",
            "schedule": crontab(hour=0, minute=0),
        },
    },
)
