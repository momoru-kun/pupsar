import asyncio
import logging
from datetime import datetime
from typing import List, Dict, Any
from sqlalchemy.orm import Session

from shared.database import SessionLocal
from shared.models import Run, Job, RunStatus, JobStatus, Agent, AgentStatus
from shared.tasks import celery_app, execute_job

logger = logging.getLogger(__name__)


class JobScheduler:
    """
    Планировщик задач для master сервера.
    Отвечает за распределение jobs по агентам и мониторинг их выполнения.
    """
    
    def __init__(self):
        self.db: Session = None
    
    def get_db(self) -> Session:
        """Получить сессию БД"""
        if self.db is None:
            self.db = SessionLocal()
        return self.db
    
    def close_db(self):
        """Закрыть сессию БД"""
        if self.db:
            self.db.close()
            self.db = None
    
    def schedule_run(self, run_id: int):
        """
        Запланировать выполнение run.
        Создает и отправляет задачи в очередь Celery для каждого job.
        """
        db = self.get_db()
        
        try:
            # Получаем run
            run = db.query(Run).filter(Run.id == run_id).first()
            if not run:
                logger.error(f"Run {run_id} not found")
                return
            
            # Обновляем статус run
            run.status = RunStatus.RUNNING
            run.started_at = datetime.utcnow()
            db.commit()
            
            # Получаем все jobs для этого run
            jobs = db.query(Job).filter(Job.run_id == run_id).all()
            
            # Для MVP запускаем jobs последовательно
            # TODO: В будущем добавить поддержку depends_on для параллельного выполнения
            for job in jobs:
                self._schedule_job(job)
            
            logger.info(f"Scheduled {len(jobs)} jobs for run {run_id}")
            
        except Exception as e:
            logger.error(f"Error scheduling run {run_id}: {e}")
            run.status = RunStatus.FAILED
            run.finished_at = datetime.utcnow()
            db.commit()
        finally:
            self.close_db()
    
    def _schedule_job(self, job: Job):
        """
        Запланировать выполнение одного job.
        Отправляет задачу в очередь Celery.
        """
        db = self.get_db()
        
        try:
            # Получаем конфигурацию pipeline для этого job
            run = db.query(Run).filter(Run.id == job.run_id).first()
            pipeline_config = run.pipeline.config
            
            # Находим конфигурацию для этого job
            job_config = None
            for jc in pipeline_config.get("jobs", []):
                if jc["name"] == job.name:
                    job_config = jc
                    break
            
            if not job_config:
                logger.error(f"Job config not found for job {job.id}")
                job.status = JobStatus.FAILED
                job.error_message = "Job configuration not found"
                db.commit()
                return
            
            # Отправляем задачу в Celery
            task = execute_job.apply_async(
                args=[job.id, job_config],
                queue="default"
            )
            
            logger.info(f"Scheduled job {job.id} with task {task.id}")
            
        except Exception as e:
            logger.error(f"Error scheduling job {job.id}: {e}")
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            db.commit()
    
    def check_run_completion(self, run_id: int):
        """
        Проверить завершенность run.
        Обновляет статус run на основе статусов всех jobs.
        """
        db = self.get_db()
        
        try:
            run = db.query(Run).filter(Run.id == run_id).first()
            if not run:
                return
            
            # Если run уже завершен, ничего не делаем
            if run.status in [RunStatus.SUCCESS, RunStatus.FAILED, RunStatus.CANCELLED]:
                return
            
            # Получаем все jobs
            jobs = db.query(Job).filter(Job.run_id == run_id).all()
            
            # Проверяем статусы
            all_finished = all(
                job.status in [JobStatus.SUCCESS, JobStatus.FAILED, JobStatus.CANCELLED, JobStatus.SKIPPED]
                for job in jobs
            )
            
            if not all_finished:
                return
            
            # Определяем финальный статус run
            has_failed = any(job.status == JobStatus.FAILED for job in jobs)
            has_cancelled = any(job.status == JobStatus.CANCELLED for job in jobs)
            
            if has_failed:
                run.status = RunStatus.FAILED
            elif has_cancelled:
                run.status = RunStatus.CANCELLED
            else:
                run.status = RunStatus.SUCCESS
            
            run.finished_at = datetime.utcnow()
            db.commit()
            
            logger.info(f"Run {run_id} completed with status {run.status}")
            
        except Exception as e:
            logger.error(f"Error checking run completion {run_id}: {e}")
        finally:
            self.close_db()
    
    def get_available_agent(self) -> Agent:
        """
        Получить доступного агента для выполнения задачи.
        Возвращает агента со статусом ONLINE.
        """
        db = self.get_db()
        
        # Находим онлайн агентов
        agent = db.query(Agent).filter(
            Agent.status == AgentStatus.ONLINE
        ).first()
        
        return agent
    
    async def monitor_jobs(self):
        """
        Фоновая задача для мониторинга выполнения jobs.
        Проверяет завершенность runs и обновляет статусы.
        """
        while True:
            try:
                db = self.get_db()
                
                # Находим все активные runs
                active_runs = db.query(Run).filter(
                    Run.status.in_([RunStatus.PENDING, RunStatus.RUNNING])
                ).all()
                
                for run in active_runs:
                    self.check_run_completion(run.id)
                
                self.close_db()
                
            except Exception as e:
                logger.error(f"Error in monitor_jobs: {e}")
            
            # Проверяем каждые 10 секунд
            await asyncio.sleep(10)


# Глобальный экземпляр планировщика
scheduler = JobScheduler()

