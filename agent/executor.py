import subprocess
import logging
from datetime import datetime
from typing import Dict, Any, List
from sqlalchemy.orm import Session

from shared.database import SessionLocal
from shared.models import Job, JobStatus

logger = logging.getLogger(__name__)


class JobExecutor:
    """
    Выполнитель jobs на агенте.
    Запускает команды в изолированной среде и обновляет статус в БД.
    """
    
    def execute_job(self, job_id: int, job_config: Dict[str, Any]) -> bool:
        """
        Выполнить job.
        
        Args:
            job_id: ID job в БД
            job_config: Конфигурация job (steps, env, etc)
            
        Returns:
            True если job выполнен успешно, False в противном случае
        """
        # Создаем новую сессию БД для каждого job
        db = SessionLocal()
        
        try:
            # Получаем job из БД
            job = db.query(Job).filter(Job.id == job_id).first()
            if not job:
                logger.error(f"Job {job_id} not found")
                return False
            
            # Обновляем статус на RUNNING
            job.status = JobStatus.RUNNING
            job.started_at = datetime.utcnow()
            job.logs = f"Starting job '{job.name}'...\n"
            db.commit()
            db.refresh(job)  # Обновляем объект после commit
            
            logger.info(f"Executing job {job_id}: {job.name}")
            
            # Выполняем шаги
            steps = job_config.get("steps", [])
            for i, step in enumerate(steps):
                step_number = i + 1
                logger.info(f"Job {job_id}: executing step {step_number}/{len(steps)}")
                
                success = self._execute_step(job, step, step_number, db)
                
                if not success:
                    # Если шаг провалился, останавливаем выполнение
                    job.status = JobStatus.FAILED
                    job.finished_at = datetime.utcnow()
                    db.commit()
                    logger.error(f"Job {job_id} failed at step {step_number}")
                    return False
            
            # Все шаги выполнены успешно
            job.status = JobStatus.SUCCESS
            job.finished_at = datetime.utcnow()
            job.logs += f"\nJob '{job.name}' completed successfully\n"
            db.flush()
            db.commit()
            
            logger.info(f"Job {job_id} completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error executing job {job_id}: {e}")
            
            try:
                # Перезагружаем job на случай если объект стал detached
                job = db.query(Job).filter(Job.id == job_id).first()
                if job:
                    job.status = JobStatus.FAILED
                    job.error_message = str(e)
                    job.finished_at = datetime.utcnow()
                    job.logs += f"\nError: {str(e)}\n"
                    db.flush()
                    db.commit()
            except Exception as commit_error:
                logger.error(f"Error updating job status: {commit_error}")
            
            return False
        
        finally:
            db.close()
    
    def _execute_step(self, job: Job, step: Dict[str, Any], step_number: int, db: Session) -> bool:
        """
        Выполнить один шаг job.
        
        Args:
            job: Объект Job из БД
            step: Конфигурация шага
            step_number: Номер шага
            db: Сессия БД
            
        Returns:
            True если шаг выполнен успешно, False в противном случае
        """
        
        try:
            # Получаем команду для выполнения
            command = step.get("run", "")
            if not command:
                logger.warning(f"Step {step_number} has no command")
                return True
            
            # Логируем начало выполнения команды
            job.logs += f"\n[Step {step_number}] Running: {command}\n"
            db.flush()  # Немедленно записываем в БД
            db.commit()
            
            # Выполняем команду в shell
            process = subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Ждем завершения и получаем вывод
            stdout, stderr = process.communicate()
            
            # Добавляем вывод в логи
            if stdout:
                job.logs += stdout
            if stderr:
                job.logs += f"[STDERR]\n{stderr}"
            
            db.flush()  # Немедленно записываем в БД
            db.commit()
            
            # Проверяем код возврата
            if process.returncode != 0:
                error_msg = f"Step {step_number} failed with exit code {process.returncode}"
                job.logs += f"\n{error_msg}\n"
                job.error_message = error_msg
                db.flush()
                db.commit()
                return False
            
            job.logs += f"[Step {step_number}] Completed successfully\n"
            db.flush()
            db.commit()
            return True
            
        except Exception as e:
            logger.error(f"Error executing step {step_number}: {e}")
            job.logs += f"\n[Step {step_number}] Error: {str(e)}\n"
            job.error_message = str(e)
            db.flush()
            db.commit()
            return False


# Глобальный экземпляр executor
executor = JobExecutor()

