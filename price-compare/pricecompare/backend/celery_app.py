"""Celery application instance."""

from celery import Celery

from .app.config import settings


celery_app = Celery(
    "pricecompare",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["backend.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    task_track_started=True,
)

