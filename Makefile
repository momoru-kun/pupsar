.PHONY: help install dev-install db-init db-reset run-master run-agent run-all docker-up docker-down clean

help:
	@echo "Pupsar CI/CD Platform - Makefile команды"
	@echo ""
	@echo "Установка:"
	@echo "  make install        - Установить зависимости"
	@echo "  make dev-install    - Установить зависимости для разработки"
	@echo ""
	@echo "База данных:"
	@echo "  make db-init        - Инициализировать БД"
	@echo "  make db-reset       - Сбросить и пересоздать БД"
	@echo ""
	@echo "Запуск:"
	@echo "  make docker-up      - Запустить PostgreSQL и Redis"
	@echo "  make docker-down    - Остановить Docker контейнеры"
	@echo "  make run-master     - Запустить Master сервер"
	@echo "  make run-agent      - Запустить Agent"
	@echo ""
	@echo "Разное:"
	@echo "  make example        - Создать и запустить пример пайплайна"
	@echo "  make clean          - Очистить временные файлы"

install:
	pip install -r requirements.txt

dev-install:
	pip install -r requirements.txt
	pip install pytest black ruff

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

db-init:
	python scripts/init_db.py

db-reset:
	docker-compose down -v
	docker-compose up -d
	sleep 3
	python scripts/init_db.py

run-master:
	python -m master.main

run-agent:
	python -m agent.main

example:
	python scripts/example_pipeline.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache
	rm -rf repos/

