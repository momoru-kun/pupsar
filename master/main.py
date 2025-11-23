import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from master.api import pipelines, runs, agents, webhooks
from master.ui import routes as ui_routes

# Создаем FastAPI приложение
app = FastAPI(
    title="Pupsar CI/CD Platform",
    description="CI/CD платформа с master-agent архитектурой",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутеры API
app.include_router(pipelines.router, prefix="/api")
app.include_router(runs.router, prefix="/api")
app.include_router(agents.router, prefix="/api")
app.include_router(webhooks.router, prefix="/api")

# Подключаем UI роутер
app.include_router(ui_routes.router)


@app.get("/", response_class=HTMLResponse)
async def root():
    """Главная страница"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Pupsar CI/CD</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 1200px;
                margin: 50px auto;
                padding: 20px;
            }
            h1 { color: #333; }
            .links { margin-top: 30px; }
            .links a {
                display: inline-block;
                margin: 10px;
                padding: 10px 20px;
                background: #007bff;
                color: white;
                text-decoration: none;
                border-radius: 5px;
            }
            .links a:hover { background: #0056b3; }
        </style>
    </head>
    <body>
        <h1>Pupsar CI/CD Platform</h1>
        <p>Добро пожаловать в Pupsar CI/CD платформу!</p>
        <div class="links">
            <a href="/docs">API документация</a>
            <a href="/ui">Веб-интерфейс</a>
        </div>
    </body>
    </html>
    """


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(
        "master.main:app",
        host=settings.MASTER_HOST,
        port=settings.MASTER_PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )

