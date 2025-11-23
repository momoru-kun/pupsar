#!/usr/bin/env python3
"""
Скрипт для инициализации базы данных и создания таблиц.
"""
import sys
import os

# Добавляем корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.database import engine, Base
from shared.models import Pipeline, Run, Job, Agent

def init_db():
    """Создать все таблицы в БД"""
    print("Создание таблиц в базе данных...")
    Base.metadata.create_all(bind=engine)
    print("Таблицы успешно созданы!")

if __name__ == "__main__":
    init_db()

