from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from shared.database import get_db
from shared.models import Run, Pipeline, Job, RunStatus, JobStatus
from shared.schemas import RunCreate, RunResponse, JobResponse
from master.scheduler import scheduler

router = APIRouter(prefix="/runs", tags=["runs"])


@router.get("", response_model=List[RunResponse])
def list_runs(
    pipeline_id: int = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Получить список запусков пайплайнов"""
    query = db.query(Run)
    
    if pipeline_id:
        query = query.filter(Run.pipeline_id == pipeline_id)
    
    runs = query.order_by(Run.created_at.desc()).offset(skip).limit(limit).all()
    return runs


@router.get("/{run_id}", response_model=RunResponse)
def get_run(run_id: int, db: Session = Depends(get_db)):
    """Получить информацию о запуске"""
    run = db.query(Run).filter(Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


@router.get("/{run_id}/jobs", response_model=List[JobResponse])
def get_run_jobs(run_id: int, db: Session = Depends(get_db)):
    """Получить все jobs запуска"""
    run = db.query(Run).filter(Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    jobs = db.query(Job).filter(Job.run_id == run_id).all()
    return jobs


@router.post("", response_model=RunResponse, status_code=status.HTTP_201_CREATED)
def create_run(run: RunCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Создать новый запуск пайплайна"""
    # Проверяем существование пайплайна
    pipeline = db.query(Pipeline).filter(Pipeline.id == run.pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    # Создаем запуск
    db_run = Run(**run.model_dump())
    db.add(db_run)
    db.commit()
    db.refresh(db_run)
    
    # Создаем jobs на основе конфигурации пайплайна
    pipeline_config = pipeline.config
    if "jobs" in pipeline_config:
        for job_config in pipeline_config["jobs"]:
            db_job = Job(
                run_id=db_run.id,
                name=job_config["name"],
                status=JobStatus.PENDING
            )
            db.add(db_job)
        db.commit()
    
    # Запускаем планировщик в фоновом режиме
    background_tasks.add_task(scheduler.schedule_run, db_run.id)
    
    return db_run


@router.post("/{run_id}/cancel", response_model=RunResponse)
def cancel_run(run_id: int, db: Session = Depends(get_db)):
    """Отменить запуск"""
    run = db.query(Run).filter(Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    if run.status in [RunStatus.SUCCESS, RunStatus.FAILED, RunStatus.CANCELLED]:
        raise HTTPException(status_code=400, detail="Run already finished")
    
    run.status = RunStatus.CANCELLED
    run.finished_at = datetime.utcnow()
    
    # Отменяем все pending и running jobs
    jobs = db.query(Job).filter(
        Job.run_id == run_id,
        Job.status.in_([JobStatus.PENDING, JobStatus.RUNNING])
    ).all()
    
    for job in jobs:
        job.status = JobStatus.CANCELLED
        if not job.finished_at:
            job.finished_at = datetime.utcnow()
    
    db.commit()
    db.refresh(run)
    return run

