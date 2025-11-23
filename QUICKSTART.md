# Быстрый старт Pupsar CI/CD

## Предварительные требования

- Python 3.9+
- Docker и Docker Compose
- Git

## Установка

### 1. Клонирование и настройка окружения

```bash
# Создание виртуального окружения
python -m venv venv
source venv/bin/activate  # для Windows: venv\Scripts\activate

# Установка зависимостей
pip install -r requirements.txt
```

### 2. Настройка конфигурации

```bash
# Копирование примера конфигурации
cp env.example .env

# Отредактируйте .env при необходимости
```

### 3. Запуск инфраструктуры

```bash
# Запуск PostgreSQL и Redis
docker-compose up -d

# Проверка статуса
docker-compose ps
```

### 4. Инициализация базы данных

```bash
# Создание таблиц
python scripts/init_db.py
```

### 5. Запуск Master сервера

В первом терминале:

```bash
python -m master.main
```

Master сервер запустится на http://localhost:8000

### 6. Запуск Agent(ов)

Во втором терминале:

```bash
# Активируйте виртуальное окружение
source venv/bin/activate

# Установите имя агента
export AGENT_NAME=agent-1

# Запустите агент (способ 1 - через Python)
python -m agent.main

# ИЛИ способ 2 - напрямую через Celery CLI
celery -A agent.worker worker --loglevel=info --pool=solo
```

Для запуска дополнительных агентов повторите команду с другим AGENT_NAME.

## Использование

### Веб-интерфейс

Откройте в браузере: http://localhost:8000/ui

### API документация

Swagger UI: http://localhost:8000/docs

### Создание примерного пайплайна

```bash
# В третьем терминале
python scripts/example_pipeline.py
```

Этот скрипт создаст пример пайплайна и запустит его.

## Проверка работы

1. Откройте UI: http://localhost:8000/ui
2. Перейдите в раздел "Агенты" и убедитесь, что агент онлайн
3. Перейдите в раздел "Пайплайны" и создайте новый пайплайн через API
4. Запустите пайплайн и наблюдайте за выполнением в реальном времени

## Создание пайплайна через API

```bash
curl -X POST "http://localhost:8000/api/pipelines" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-pipeline",
    "repository_url": "https://github.com/user/repo.git",
    "config": {
      "name": "my-pipeline",
      "jobs": [
        {
          "name": "test",
          "steps": [
            {"run": "echo Hello World"},
            {"run": "echo Pipeline works!"}
          ],
          "depends_on": []
        }
      ]
    }
  }'
```

## Запуск пайплайна

```bash
curl -X POST "http://localhost:8000/api/runs" \
  -H "Content-Type: application/json" \
  -d '{
    "pipeline_id": 1,
    "triggered_by": "manual",
    "branch": "main"
  }'
```

## Остановка

```bash
# Остановить Master и Agent (Ctrl+C в соответствующих терминалах)

# Остановить Docker контейнеры
docker-compose down
```

## Troubleshooting

### Порты заняты

Если порты 5432 (PostgreSQL), 6379 (Redis) или 8000 (Master) заняты, измените их в `.env` и `docker-compose.yml`.

### Агент не подключается

Проверьте:
- Master сервер запущен
- Правильный AGENT_NAME установлен
- Redis доступен

### Jobs не выполняются

Проверьте:
- Агент запущен и онлайн (в UI)
- Redis работает
- Логи агента в консоли

