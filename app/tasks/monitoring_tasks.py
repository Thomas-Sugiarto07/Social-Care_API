from app.tasks.celery_app import celery_app
from app.db.database import SessionLocal
from app.services.monitoring_service import check_missed_checkins
import asyncio


@celery_app.task
def check_missed_checkins_task():
    db = SessionLocal()
    try:
        asyncio.run(check_missed_checkins(db))
    finally:
        db.close()