# Pupsar - CI/CD Platform

MVP CI/CD платформа с архитектурой master-agent на Python.

## Возможности

- **Master-Agent архитектура**: Масштабируемая система с независимыми воркерами
- **REST API**: Полный API для управления пайплайнами
- **Веб-интерфейс**: Современный UI для мониторинга в реальном времени
- **Git интеграция**: Webhooks для GitHub и GitLab
- **Очередь задач**: Надежная система распределения задач через Celery
- **Логирование**: Детальные логи выполнения каждого job

## Архитектура

### Master (Планировщик)
- REST API для управления пайплайнами и запусками
- Веб-интерфейс для мониторинга
- Планировщик задач (не выполняет код)
- Обработчик Git webhooks

### Agent (Воркер)
- Независимые процессы, получающие задачи из очереди
- Выполнение jobs в изолированной среде
- Отправка логов и статусов обратно в master
- Heartbeat механизм для мониторинга состояния

## Технологический стек

- **FastAPI** - REST API и веб-сервер
- **PostgreSQL** - основная БД для пайплайнов, jobs, runs, логов
- **Redis** - очередь задач + pub/sub для real-time коммуникации
- **Celery** - система очередей задач
- **SQLAlchemy + Alembic** - ORM и миграции БД
- **GitPython** - работа с Git репозиториями

## Быстрый старт

См. [QUICKSTART.md](QUICKSTART.md) для детальных инструкций.

Краткая версия:

```bash
# 1. Установка зависимостей
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Запуск инфраструктуры
docker-compose up -d

# 3. Инициализация БД
python scripts/init_db.py

# 4. Запуск Master
python -m master.main

# 5. Запуск Agent (в другом терминале)
AGENT_NAME=agent-1 python -m agent.main

# 6. Создание примера
python scripts/example_pipeline.py
```

## Использование

### Веб-интерфейс

Откройте http://localhost:8000/ui для доступа к дашборду.

- Просмотр всех пайплайнов
- Мониторинг запусков в реальном времени
- Просмотр логов выполнения
- Статус агентов

### API

Swagger UI: http://localhost:8000/docs

#### Создание пайплайна

```bash
curl -X POST "http://localhost:8000/api/pipelines" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-pipeline",
    "config": {
      "name": "my-pipeline",
      "jobs": [
        {
          "name": "build",
          "steps": [{"run": "echo Building..."}],
          "depends_on": []
        }
      ]
    }
  }'
```

#### Запуск пайплайна

```bash
curl -X POST "http://localhost:8000/api/runs" \
  -H "Content-Type: application/json" \
  -d '{"pipeline_id": 1, "triggered_by": "manual"}'
```

### Формат конфигурации пайплайна

```json
{
  "name": "example-pipeline",
  "jobs": [
    {
      "name": "build",
      "steps": [
        {"run": "echo 'Building...'"},
        {"run": "make build"}
      ],
      "depends_on": []
    },
    {
      "name": "test",
      "steps": [
        {"run": "pytest tests/"}
      ],
      "depends_on": ["build"]
    }
  ]
}
```

## Git интеграция

### Настройка webhook

Для GitHub:
```
POST http://your-server:8000/api/webhooks/github/{pipeline_name}
```

Для GitLab:
```
POST http://your-server:8000/api/webhooks/gitlab/{pipeline_name}
```

## Структура проекта

```
pupsar/
├── master/              # Master сервер
│   ├── api/            # REST API endpoints
│   ├── ui/             # Веб-интерфейс
│   ├── main.py         # Entry point
│   └── scheduler.py    # Планировщик задач
├── agent/              # Agent воркер
│   ├── executor.py     # Выполнение jobs
│   ├── worker.py       # Celery worker
│   └── main.py         # Entry point
├── shared/             # Общий код
│   ├── models.py       # SQLAlchemy модели
│   ├── schemas.py      # Pydantic схемы
│   ├── database.py     # DB подключение
│   ├── tasks.py        # Celery задачи
│   └── git_utils.py    # Git утилиты
├── scripts/            # Вспомогательные скрипты
└── migrations/         # Alembic миграции
```

## Разработка

### Требования

- Python 3.9+
- Docker и Docker Compose
- PostgreSQL 16
- Redis 7

### Тестирование

```bash
# TODO: Добавить тесты
```

## Roadmap

- [ ] Поддержка Docker контейнеров для jobs
- [ ] Управление артефактами
- [ ] Секреты и переменные окружения
- [ ] Параллельное выполнение jobs (depends_on)
- [ ] WebSocket для real-time логов
- [ ] Scheduled pipelines (cron)
- [ ] Статистика и аналитика
- [ ] Авторизация и аутентификация
- [ ] Multi-tenancy

## Лицензия

MIT

