from fastapi import APIRouter, Depends, HTTPException, status, Request, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Dict, Any

from shared.database import get_db
from shared.models import Pipeline, Run, Job, JobStatus
from shared.schemas import RunResponse
from master.scheduler import scheduler

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/github/{pipeline_name}", response_model=RunResponse)
async def github_webhook(
    pipeline_name: str,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Обработчик webhook от GitHub
    Запускает пайплайн при push или pull_request
    """
    # Получаем пайплайн
    pipeline = db.query(Pipeline).filter(Pipeline.name == pipeline_name).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    # Парсим payload от GitHub
    payload = await request.json()
    
    # Определяем тип события
    event_type = request.headers.get("X-GitHub-Event", "push")
    
    # Извлекаем информацию о коммите
    commit_sha = None
    branch = None
    
    if event_type == "push":
        commit_sha = payload.get("after")
        ref = payload.get("ref", "")
        branch = ref.replace("refs/heads/", "") if ref.startswith("refs/heads/") else ref
    elif event_type == "pull_request":
        pr = payload.get("pull_request", {})
        commit_sha = pr.get("head", {}).get("sha")
        branch = pr.get("head", {}).get("ref")
    
    # Создаем новый запуск
    db_run = Run(
        pipeline_id=pipeline.id,
        triggered_by=f"github_{event_type}",
        commit_sha=commit_sha,
        branch=branch
    )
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
    
    # Запускаем планировщик
    background_tasks.add_task(scheduler.schedule_run, db_run.id)
    
    return db_run


@router.post("/gitlab/{pipeline_name}", response_model=RunResponse)
async def gitlab_webhook(
    pipeline_name: str,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Обработчик webhook от GitLab
    Запускает пайплайн при push или merge_request
    """
    pipeline = db.query(Pipeline).filter(Pipeline.name == pipeline_name).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    payload = await request.json()
    
    # GitLab использует поле object_kind для типа события
    event_type = payload.get("object_kind", "push")
    
    commit_sha = None
    branch = None
    
    if event_type == "push":
        commit_sha = payload.get("after")
        branch = payload.get("ref", "").replace("refs/heads/", "")
    elif event_type == "merge_request":
        mr = payload.get("object_attributes", {})
        commit_sha = mr.get("last_commit", {}).get("id")
        branch = mr.get("source_branch")
    
    db_run = Run(
        pipeline_id=pipeline.id,
        triggered_by=f"gitlab_{event_type}",
        commit_sha=commit_sha,
        branch=branch
    )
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
    
    # Запускаем планировщик
    background_tasks.add_task(scheduler.schedule_run, db_run.id)
    
    return db_run

