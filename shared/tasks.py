from celery import Celery
from config import settings

# Инициализация Celery приложения
celery_app = Celery(
    "pupsar",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_send_sent_event=True,
)


@celery_app.task(name="execute_job")
def execute_job(job_id: int, job_config: dict):
    """
    Задача для выполнения job на агенте.
    
    Args:
        job_id: ID job в БД
        job_config: Конфигурация job (steps, env, etc)
    """
    # Эта задача будет реализована в agent/executor.py
    # Здесь только объявление для Celery
    pass

