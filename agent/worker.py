import logging
from celery import Task
from celery.signals import worker_ready, worker_shutdown

from shared.tasks import celery_app, execute_job
from agent.executor import executor
from config import settings

logger = logging.getLogger(__name__)


class JobTask(Task):
    """Кастомный класс задачи для обработки jobs"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Вызывается при провале задачи"""
        logger.error(f"Task {task_id} failed: {exc}")
        super().on_failure(exc, task_id, args, kwargs, einfo)
    
    def on_success(self, retval, task_id, args, kwargs):
        """Вызывается при успешном выполнении задачи"""
        logger.info(f"Task {task_id} completed successfully")
        super().on_success(retval, task_id, args, kwargs)


@celery_app.task(bind=True, base=JobTask, name="execute_job")
def execute_job_task(self, job_id: int, job_config: dict):
    """
    Celery задача для выполнения job.
    
    Args:
        job_id: ID job в БД
        job_config: Конфигурация job
    """
    logger.info(f"Worker {settings.AGENT_NAME} executing job {job_id}")
    
    try:
        success = executor.execute_job(job_id, job_config)
        return {"success": success, "job_id": job_id}
    except Exception as e:
        logger.error(f"Error in execute_job_task: {e}")
        raise


@worker_ready.connect
def on_worker_ready(sender, **kwargs):
    """Вызывается когда worker готов к работе"""
    logger.info(f"Worker {settings.AGENT_NAME} is ready")
    # TODO: Зарегистрировать агента через API


@worker_shutdown.connect
def on_worker_shutdown(sender, **kwargs):
    """Вызывается при остановке worker"""
    logger.info(f"Worker {settings.AGENT_NAME} is shutting down")
    # TODO: Обновить статус агента на OFFLINE через API


# Конфигурация Celery worker
celery_app.conf.update(
    worker_prefetch_multiplier=1,  # Берем по одной задаче за раз
    worker_max_tasks_per_child=50,  # Перезапускаем worker после 50 задач
)

