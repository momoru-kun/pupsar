from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from shared.database import get_db
from shared.models import Agent, AgentStatus
from shared.schemas import AgentCreate, AgentResponse, AgentHeartbeat

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("", response_model=List[AgentResponse])
def list_agents(db: Session = Depends(get_db)):
    """Получить список всех агентов"""
    agents = db.query(Agent).all()
    return agents


@router.get("/{agent_id}", response_model=AgentResponse)
def get_agent(agent_id: int, db: Session = Depends(get_db)):
    """Получить информацию об агенте"""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent


@router.post("/register", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
def register_agent(agent: AgentCreate, db: Session = Depends(get_db)):
    """Зарегистрировать новый агент"""
    # Проверяем, существует ли агент с таким именем
    existing = db.query(Agent).filter(Agent.name == agent.name).first()
    if existing:
        # Если агент уже существует, обновляем его статус
        existing.status = AgentStatus.ONLINE
        existing.last_heartbeat = datetime.utcnow()
        existing.capabilities = agent.capabilities
        db.commit()
        db.refresh(existing)
        return existing
    
    # Создаем нового агента
    db_agent = Agent(
        **agent.model_dump(),
        status=AgentStatus.ONLINE,
        last_heartbeat=datetime.utcnow()
    )
    db.add(db_agent)
    db.commit()
    db.refresh(db_agent)
    return db_agent


@router.post("/heartbeat", response_model=AgentResponse)
def agent_heartbeat(heartbeat: AgentHeartbeat, db: Session = Depends(get_db)):
    """Обновить heartbeat агента"""
    agent = db.query(Agent).filter(Agent.name == heartbeat.agent_name).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    agent.status = heartbeat.status
    agent.last_heartbeat = datetime.utcnow()
    agent.capabilities = heartbeat.capabilities
    
    db.commit()
    db.refresh(agent)
    return agent

