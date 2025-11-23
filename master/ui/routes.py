from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from shared.database import get_db
from shared.models import Pipeline, Run, Agent

router = APIRouter(prefix="/ui", tags=["ui"])
templates = Jinja2Templates(directory="master/ui/templates")


@router.get("", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    """Главная страница дашборда"""
    pipelines = db.query(Pipeline).all()
    recent_runs = db.query(Run).order_by(Run.created_at.desc()).limit(10).all()
    agents = db.query(Agent).all()
    
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "pipelines": pipelines,
            "recent_runs": recent_runs,
            "agents": agents,
        }
    )


@router.get("/pipelines", response_class=HTMLResponse)
async def pipelines_page(request: Request, db: Session = Depends(get_db)):
    """Страница со списком пайплайнов"""
    pipelines = db.query(Pipeline).all()
    
    return templates.TemplateResponse(
        "pipelines.html",
        {"request": request, "pipelines": pipelines}
    )


@router.get("/pipelines/{pipeline_id}", response_class=HTMLResponse)
async def pipeline_detail(request: Request, pipeline_id: int, db: Session = Depends(get_db)):
    """Детальная страница пайплайна"""
    pipeline = db.query(Pipeline).filter(Pipeline.id == pipeline_id).first()
    runs = db.query(Run).filter(Run.pipeline_id == pipeline_id).order_by(Run.created_at.desc()).limit(20).all()
    
    return templates.TemplateResponse(
        "pipeline_detail.html",
        {"request": request, "pipeline": pipeline, "runs": runs}
    )


@router.get("/runs/{run_id}", response_class=HTMLResponse)
async def run_detail(request: Request, run_id: int, db: Session = Depends(get_db)):
    """Детальная страница запуска"""
    run = db.query(Run).filter(Run.id == run_id).first()
    
    return templates.TemplateResponse(
        "run_detail.html",
        {"request": request, "run": run}
    )


@router.get("/agents", response_class=HTMLResponse)
async def agents_page(request: Request, db: Session = Depends(get_db)):
    """Страница со списком агентов"""
    agents = db.query(Agent).all()
    
    return templates.TemplateResponse(
        "agents.html",
        {"request": request, "agents": agents}
    )

