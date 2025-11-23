import os
import logging
from typing import Optional
from git import Repo, GitCommandError
from pathlib import Path

from config import settings

logger = logging.getLogger(__name__)


class GitRepository:
    """Утилиты для работы с Git репозиториями"""
    
    def __init__(self, repository_url: str, local_path: Optional[str] = None):
        """
        Инициализация Git репозитория.
        
        Args:
            repository_url: URL Git репозитория
            local_path: Локальный путь для клонирования (опционально)
        """
        self.repository_url = repository_url
        
        if local_path:
            self.local_path = local_path
        else:
            # Генерируем путь на основе URL репозитория
            repo_name = self._extract_repo_name(repository_url)
            self.local_path = os.path.join(settings.GIT_REPOS_PATH, repo_name)
        
        self.repo: Optional[Repo] = None
    
    def _extract_repo_name(self, url: str) -> str:
        """Извлечь имя репозитория из URL"""
        # Убираем .git в конце
        if url.endswith(".git"):
            url = url[:-4]
        
        # Берем последнюю часть пути
        parts = url.rstrip("/").split("/")
        return parts[-1] if parts else "repo"
    
    def clone_or_pull(self, branch: Optional[str] = None, commit_sha: Optional[str] = None) -> bool:
        """
        Клонировать репозиторий или обновить существующий.
        
        Args:
            branch: Ветка для checkout
            commit_sha: Конкретный коммит для checkout
            
        Returns:
            True если операция успешна, False в противном случае
        """
        try:
            # Создаем директорию для репозиториев если её нет
            os.makedirs(settings.GIT_REPOS_PATH, exist_ok=True)
            
            if os.path.exists(self.local_path):
                # Репозиторий уже существует, делаем pull
                logger.info(f"Repository exists at {self.local_path}, pulling updates")
                self.repo = Repo(self.local_path)
                
                # Переключаемся на нужную ветку
                if branch:
                    try:
                        self.repo.git.checkout(branch)
                    except GitCommandError:
                        # Ветка может быть удаленной
                        self.repo.git.checkout(f"origin/{branch}", b=branch)
                
                # Обновляем код
                origin = self.repo.remotes.origin
                origin.pull()
            else:
                # Клонируем репозиторий
                logger.info(f"Cloning repository {self.repository_url} to {self.local_path}")
                self.repo = Repo.clone_from(
                    self.repository_url,
                    self.local_path,
                    branch=branch if branch else None
                )
            
            # Если указан конкретный коммит, переключаемся на него
            if commit_sha:
                logger.info(f"Checking out commit {commit_sha}")
                self.repo.git.checkout(commit_sha)
            
            logger.info(f"Repository ready at {self.local_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error cloning/pulling repository: {e}")
            return False
    
    def get_config_file(self, config_filename: str = ".pupsar.yml") -> Optional[str]:
        """
        Получить путь к конфигурационному файлу пайплайна.
        
        Args:
            config_filename: Имя файла конфигурации
            
        Returns:
            Путь к файлу или None если файл не найден
        """
        if not self.repo:
            return None
        
        config_path = os.path.join(self.local_path, config_filename)
        
        if os.path.exists(config_path):
            return config_path
        
        logger.warning(f"Config file {config_filename} not found in repository")
        return None
    
    def read_config(self, config_filename: str = ".pupsar.yml") -> Optional[str]:
        """
        Прочитать содержимое конфигурационного файла.
        
        Args:
            config_filename: Имя файла конфигурации
            
        Returns:
            Содержимое файла или None
        """
        config_path = self.get_config_file(config_filename)
        
        if not config_path:
            return None
        
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading config file: {e}")
            return None
    
    def get_working_directory(self) -> str:
        """Получить рабочую директорию репозитория"""
        return self.local_path
    
    def cleanup(self):
        """Очистить клонированный репозиторий"""
        try:
            if os.path.exists(self.local_path):
                import shutil
                shutil.rmtree(self.local_path)
                logger.info(f"Cleaned up repository at {self.local_path}")
        except Exception as e:
            logger.error(f"Error cleaning up repository: {e}")

