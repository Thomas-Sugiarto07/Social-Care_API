from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "social_care",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "check-missed-checkins": {
            "task": "app.tasks.monitoring_tasks.check_missed_checkins_task",
            "schedule": 3600.0,  # Run every hour
        },
    },
)