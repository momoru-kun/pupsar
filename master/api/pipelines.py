from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from shared.database import get_db
from shared.models import Pipeline
from shared.schemas import PipelineCreate, PipelineUpdate, PipelineResponse

router = APIRouter(prefix="/pipelines", tags=["pipelines"])


@router.get("", response_model=List[PipelineResponse])
def list_pipelines(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получить список всех пайплайнов"""
    pipelines = db.query(Pipeline).offset(skip).limit(limit).all()
    return pipelines


@router.get("/{pipeline_id}", response_model=PipelineResponse)
def get_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    """Получить пайплайн по ID"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    return pipeline


@router.post("", response_model=PipelineResponse, status_code=status.HTTP_201_CREATED)
def create_pipeline(pipeline: PipelineCreate, db: Session = Depends(get_db)):
    """Создать новый пайплайн"""
    # Проверка на уникальность имени
    existing = db.query(Pipeline).filter(Pipeline.name == pipeline.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Pipeline with this name already exists")
    
    db_pipeline = Pipeline(**pipeline.model_dump())
    db.add(db_pipeline)
    db.commit()
    db.refresh(db_pipeline)
    return db_pipeline


@router.put("/{pipeline_id}", response_model=PipelineResponse)
def update_pipeline(pipeline_id: int, pipeline: PipelineUpdate, db: Session = Depends(get_db)):
    """Обновить пайплайн"""
    db_pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not db_pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    # Обновляем только переданные поля
    update_data = pipeline.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_pipeline, key, value)
    
    db.commit()
    db.refresh(db_pipeline)
    return db_pipeline


@router.delete("/{pipeline_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pipeline(pipeline_id: int, db: Session = Depends(get_db)):
    """Удалить пайплайн"""
    db_pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    if not db_pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")
    
    db.delete(db_pipeline)
    db.commit()
    return None

