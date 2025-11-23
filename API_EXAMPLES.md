# API примеры использования

Все примеры предполагают, что Master сервер запущен на `http://localhost:8000`.

## Pipelines

### Создать пайплайн

```bash
curl -X POST "http://localhost:8000/api/pipelines" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "example-build",
    "repository_url": "https://github.com/example/repo.git",
    "config": {
      "name": "example-build",
      "jobs": [
        {
          "name": "build",
          "steps": [
            {"run": "echo Starting build..."},
            {"run": "echo Building application..."},
            {"run": "sleep 2"},
            {"run": "echo Build complete!"}
          ],
          "depends_on": []
        },
        {
          "name": "test",
          "steps": [
            {"run": "echo Running tests..."},
            {"run": "echo All tests passed!"}
          ],
          "depends_on": ["build"]
        }
      ]
    }
  }'
```

### Получить все пайплайны

```bash
curl -X GET "http://localhost:8000/api/pipelines"
```

### Получить пайплайн по ID

```bash
curl -X GET "http://localhost:8000/api/pipelines/1"
```

### Обновить пайплайн

```bash
curl -X PUT "http://localhost:8000/api/pipelines/1" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "disabled"
  }'
```

### Удалить пайплайн

```bash
curl -X DELETE "http://localhost:8000/api/pipelines/1"
```

## Runs

### Запустить пайплайн

```bash
curl -X POST "http://localhost:8000/api/runs" \
  -H "Content-Type: application/json" \
  -d '{
    "pipeline_id": 1,
    "triggered_by": "manual",
    "branch": "main"
  }'
```

### Получить все запуски

```bash
curl -X GET "http://localhost:8000/api/runs"
```

### Получить запуски конкретного пайплайна

```bash
curl -X GET "http://localhost:8000/api/runs?pipeline_id=1"
```

### Получить информацию о запуске

```bash
curl -X GET "http://localhost:8000/api/runs/1"
```

### Получить jobs запуска

```bash
curl -X GET "http://localhost:8000/api/runs/1/jobs"
```

### Отменить запуск

```bash
curl -X POST "http://localhost:8000/api/runs/1/cancel"
```

## Agents

### Получить все агенты

```bash
curl -X GET "http://localhost:8000/api/agents"
```

### Получить агента по ID

```bash
curl -X GET "http://localhost:8000/api/agents/1"
```

### Зарегистрировать агента (обычно делается автоматически)

```bash
curl -X POST "http://localhost:8000/api/agents/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "agent-1",
    "capabilities": {
      "platform": "linux",
      "python_version": "3.11"
    }
  }'
```

### Отправить heartbeat (обычно делается автоматически)

```bash
curl -X POST "http://localhost:8000/api/agents/heartbeat" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_name": "agent-1",
    "status": "online",
    "capabilities": {
      "platform": "linux"
    }
  }'
```

## Webhooks

### GitHub webhook

```bash
curl -X POST "http://localhost:8000/api/webhooks/github/my-pipeline" \
  -H "Content-Type: application/json" \
  -H "X-GitHub-Event: push" \
  -d '{
    "ref": "refs/heads/main",
    "after": "abc123def456",
    "repository": {
      "name": "my-repo"
    }
  }'
```

### GitLab webhook

```bash
curl -X POST "http://localhost:8000/api/webhooks/gitlab/my-pipeline" \
  -H "Content-Type: application/json" \
  -d '{
    "object_kind": "push",
    "ref": "refs/heads/main",
    "after": "abc123def456",
    "repository": {
      "name": "my-repo"
    }
  }'
```

## Python примеры

### Создание и запуск пайплайна

```python
import requests

API_URL = "http://localhost:8000/api"

# Создать пайплайн
pipeline_data = {
    "name": "python-test",
    "config": {
        "name": "python-test",
        "jobs": [
            {
                "name": "test",
                "steps": [
                    {"run": "python --version"},
                    {"run": "echo Hello from Python!"}
                ],
                "depends_on": []
            }
        ]
    }
}

response = requests.post(f"{API_URL}/pipelines", json=pipeline_data)
pipeline = response.json()
print(f"Created pipeline: {pipeline['id']}")

# Запустить пайплайн
run_data = {
    "pipeline_id": pipeline["id"],
    "triggered_by": "python-script"
}

response = requests.post(f"{API_URL}/runs", json=run_data)
run = response.json()
print(f"Started run: {run['id']}")

# Проверить статус
import time
while True:
    response = requests.get(f"{API_URL}/runs/{run['id']}")
    run = response.json()
    print(f"Status: {run['status']}")
    
    if run['status'] in ['success', 'failed', 'cancelled']:
        break
    
    time.sleep(2)

# Получить логи
response = requests.get(f"{API_URL}/runs/{run['id']}/jobs")
jobs = response.json()

for job in jobs:
    print(f"\nJob: {job['name']}")
    print(f"Status: {job['status']}")
    print(f"Logs:\n{job['logs']}")
```

## JavaScript примеры

### Создание пайплайна

```javascript
const API_URL = 'http://localhost:8000/api';

async function createPipeline() {
  const pipelineData = {
    name: 'js-test',
    config: {
      name: 'js-test',
      jobs: [
        {
          name: 'test',
          steps: [
            { run: 'node --version' },
            { run: 'echo Hello from JavaScript!' }
          ],
          depends_on: []
        }
      ]
    }
  };

  const response = await fetch(`${API_URL}/pipelines`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(pipelineData)
  });

  const pipeline = await response.json();
  console.log('Created pipeline:', pipeline.id);
  return pipeline;
}

async function runPipeline(pipelineId) {
  const runData = {
    pipeline_id: pipelineId,
    triggered_by: 'javascript'
  };

  const response = await fetch(`${API_URL}/runs`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(runData)
  });

  const run = await response.json();
  console.log('Started run:', run.id);
  return run;
}

// Использование
createPipeline()
  .then(pipeline => runPipeline(pipeline.id))
  .then(run => console.log('Run created:', run));
```

## Конфигурация webhook в GitHub

1. Перейдите в Settings -> Webhooks -> Add webhook
2. Payload URL: `http://your-server:8000/api/webhooks/github/your-pipeline-name`
3. Content type: `application/json`
4. Events: `push`, `pull_request`
5. Active: ✓

## Конфигурация webhook в GitLab

1. Перейдите в Settings -> Webhooks
2. URL: `http://your-server:8000/api/webhooks/gitlab/your-pipeline-name`
3. Trigger: Push events, Merge request events
4. Add webhook

