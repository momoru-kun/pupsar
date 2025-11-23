# Архитектура Pupsar CI/CD

## Обзор

Pupsar - это CI/CD платформа с master-agent архитектурой, где master выступает в роли планировщика и координатора, а независимые агенты выполняют реальную работу.

## Компоненты системы

### 1. Master Server

Master - это центральный компонент системы, который отвечает за:

#### API Server (FastAPI)
- REST API для управления пайплайнами
- CRUD операции для pipelines, runs, jobs
- Webhook endpoints для Git интеграций
- Веб-интерфейс для мониторинга

#### Scheduler (Планировщик)
- Создание задач на основе конфигурации pipeline
- Распределение jobs по агентам через очередь Celery
- Мониторинг статуса выполнения runs
- Обновление статусов в БД

**Важно**: Master НЕ выполняет код пайплайнов, только управляет процессом.

### 2. Agent Workers

Agent - это независимый процесс, который:

#### Executor
- Получает задачи из очереди Celery
- Выполняет shell команды из steps
- Логирует вывод команд
- Обновляет статусы jobs в БД

#### Heartbeat
- Периодически отправляет heartbeat в master
- Регистрируется при старте
- Сообщает о своих capabilities

### 3. База данных (PostgreSQL)

Хранит:
- **pipelines** - определения пайплайнов
- **runs** - история запусков
- **jobs** - задачи внутри запусков
- **agents** - зарегистрированные агенты

### 4. Очередь задач (Redis + Celery)

- **Redis** - брокер сообщений и результатов
- **Celery** - распределенная система очередей
- Обеспечивает надежную доставку задач агентам

## Поток выполнения

### 1. Создание Pipeline

```
User -> API -> Database
```

1. Пользователь создает pipeline через API
2. Master сохраняет конфигурацию в БД

### 2. Запуск Pipeline

```
User/Webhook -> API -> Scheduler -> Celery -> Agent -> Executor
```

1. Запуск триггерится через API или webhook
2. Master создает Run и Jobs в БД
3. Scheduler отправляет задачи в очередь Celery
4. Свободный Agent получает задачу
5. Executor выполняет шаги job
6. Логи и статусы записываются в БД
7. Scheduler проверяет завершенность run

### 3. Мониторинг

```
User -> UI -> API -> Database
```

1. Пользователь открывает веб-интерфейс
2. UI запрашивает данные через API
3. Master возвращает данные из БД
4. UI отображает статусы и логи

## Масштабирование

### Горизонтальное масштабирование Agent'ов

Можно запустить любое количество агентов:

```bash
AGENT_NAME=agent-1 python -m agent.main &
AGENT_NAME=agent-2 python -m agent.main &
AGENT_NAME=agent-3 python -m agent.main &
```

Все агенты будут:
- Подключаться к одной очереди Redis
- Регистрироваться в общей БД
- Получать задачи по мере их доступности

### Вертикальное масштабирование

- **PostgreSQL**: Увеличение ресурсов, репликация
- **Redis**: Cluster mode, persistence
- **Master**: Можно запустить несколько инстансов за load balancer

## Безопасность

### Текущая реализация (MVP)

- Нет аутентификации/авторизации
- Открытый API
- Jobs выполняются от имени пользователя агента

### Рекомендации для production

1. **API Authentication**
   - JWT токены
   - API keys для webhook'ов

2. **Job Isolation**
   - Запуск jobs в Docker контейнерах
   - Ограничение ресурсов

3. **Secrets Management**
   - Шифрование секретов в БД
   - Vault интеграция

4. **Network Security**
   - HTTPS для API
   - VPC для internal коммуникации

## Отказоустойчивость

### Текущая реализация

- Celery retry механизм
- Agent heartbeat для обнаружения офлайн воркеров
- Логирование всех операций

### Улучшения для production

1. **Database**
   - Репликация PostgreSQL
   - Регулярные бэкапы

2. **Queue**
   - Redis Sentinel для HA
   - Message persistence

3. **Jobs**
   - Автоматический retry
   - Timeout механизмы
   - Dead letter queue

## Мониторинг и логирование

### Текущая реализация

- Логи в stdout
- Статусы в БД
- Веб-интерфейс для просмотра

### Улучшения для production

1. **Logging**
   - ELK stack (Elasticsearch, Logstash, Kibana)
   - Structured logging

2. **Metrics**
   - Prometheus + Grafana
   - Метрики выполнения jobs
   - Системные метрики агентов

3. **Alerting**
   - Алерты при падении агентов
   - Алерты при провале jobs
   - Slack/Email интеграция

## Расширения

### Pipeline as Code

Хранение конфигурации в репозитории:

```yaml
# .pupsar.yml
name: my-pipeline
jobs:
  - name: build
    steps:
      - run: make build
```

### Docker Support

Запуск jobs в контейнерах:

```yaml
jobs:
  - name: test
    image: python:3.11
    steps:
      - run: pytest
```

### Artifacts

Передача файлов между jobs:

```yaml
jobs:
  - name: build
    artifacts:
      - dist/**
  - name: deploy
    needs_artifacts: [build]
```

### Matrix builds

Параллельное выполнение с разными параметрами:

```yaml
jobs:
  - name: test
    matrix:
      python: [3.9, 3.10, 3.11]
    steps:
      - run: pytest
```

