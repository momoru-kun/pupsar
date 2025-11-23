#!/usr/bin/env python3
"""
Скрипт для создания примерного пайплайна.
"""
import sys
import os
import requests

# URL API
API_URL = "http://localhost:8000/api"

def create_example_pipeline():
    """Создать примерный пайплайн"""
    
    pipeline_data = {
        "name": "12212",
        "repository_url": "https://github.com/example/repo.git",
        "config": {
            "name": "example-pipeline",
            "jobs": [
                {
                    "name": "build",
                    "steps": [
                        {"run": "ls -lah"},
                        {"run": "echo 'Starting build...'"},
                        {"run": "echo 'Building application...'"},
                        {"run": "sleep 2"},
                        {"run": "echo 'Build completed!'"}
                    ],
                    "depends_on": []
                },
                {
                    "name": "test",
                    "steps": [
                        {"run": "echo 'Running tests...'"},
                        {"run": "echo 'All tests passed!'"}
                    ],
                    "depends_on": ["build"]
                }
            ]
        }
    }
    
    try:
        response = requests.post(f"{API_URL}/pipelines", json=pipeline_data)
        
        if response.status_code == 201:
            pipeline = response.json()
            print(f"Пайплайн создан успешно!")
            print(f"ID: {pipeline['id']}")
            print(f"Название: {pipeline['name']}")
            return pipeline
        else:
            print(f"Ошибка создания пайплайна: {response.text}")
            return None
            
    except Exception as e:
        print(f"Ошибка: {e}")
        return None


def trigger_pipeline(pipeline_id):
    """Запустить пайплайн"""
    
    run_data = {
        "pipeline_id": pipeline_id,
        "triggered_by": "manual",
        "branch": "main"
    }
    
    try:
        response = requests.post(f"{API_URL}/runs", json=run_data)
        
        if response.status_code == 201:
            run = response.json()
            print(f"\nЗапуск создан успешно!")
            print(f"Run ID: {run['id']}")
            print(f"Статус: {run['status']}")
            print(f"\nПосмотреть детали: http://localhost:8000/ui/runs/{run['id']}")
            return run
        else:
            print(f"Ошибка запуска пайплайна: {response.text}")
            return None
            
    except Exception as e:
        print(f"Ошибка: {e}")
        return None


if __name__ == "__main__":
    print("Создание примерного пайплайна...\n")
    
    pipeline = create_example_pipeline()
    
    if pipeline:
        print("\nЗапускаем пайплайн...")
        run = trigger_pipeline(pipeline['id'])
        
        if run:
            print("\nПайплайн запущен! Откройте UI для просмотра прогресса:")
            print(f"http://localhost:8000/ui")

