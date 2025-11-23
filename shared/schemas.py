from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from shared.models import PipelineStatus, RunStatus, JobStatus, AgentStatus


# Pipeline Schemas
class PipelineBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    repository_url: Optional[str] = Field(None, max_length=512)
    config: Dict[str, Any]


class PipelineCreate(PipelineBase):
    pass


class PipelineUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    repository_url: Optional[str] = Field(None, max_length=512)
    config: Optional[Dict[str, Any]] = None
    status: Optional[PipelineStatus] = None


class PipelineResponse(PipelineBase):
    id: int
    status: PipelineStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Run Schemas
class RunBase(BaseModel):
    triggered_by: Optional[str] = None
    commit_sha: Optional[str] = None
    branch: Optional[str] = None


class RunCreate(RunBase):
    pipeline_id: int


class RunResponse(RunBase):
    id: int
    pipeline_id: int
    status: RunStatus
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Job Schemas
class JobBase(BaseModel):
    name: str
    

class JobResponse(JobBase):
    id: int
    run_id: int
    status: JobStatus
    agent_id: Optional[int] = None
    logs: str
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Agent Schemas
class AgentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    capabilities: Dict[str, Any] = Field(default_factory=dict)


class AgentCreate(AgentBase):
    pass


class AgentHeartbeat(BaseModel):
    agent_name: str
    status: AgentStatus
    capabilities: Dict[str, Any] = Field(default_factory=dict)


class AgentResponse(AgentBase):
    id: int
    status: AgentStatus
    last_heartbeat: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Pipeline Config Schema (для валидации YAML)
class PipelineStepConfig(BaseModel):
    run: str


class PipelineJobConfig(BaseModel):
    name: str
    steps: List[PipelineStepConfig]
    depends_on: List[str] = Field(default_factory=list)


class PipelineConfigSchema(BaseModel):
    name: str
    jobs: List[PipelineJobConfig]

