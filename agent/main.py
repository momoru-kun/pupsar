import logging
import sys
import time
from datetime import datetime
import requests
from threading import Thread

from config import settings
from shared.models import AgentStatus

# Настройка логирования
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper()),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

logger = logging.getLogger(__name__)


class AgentHeartbeat:
    """Отправка heartbeat в master для регистрации агента"""
    
    def __init__(self):
        self.agent_name = settings.AGENT_NAME or f"agent-{int(time.time())}"
        self.running = True
        self.master_url = f"http://{settings.MASTER_HOST}:{settings.MASTER_PORT}"
    
    def register(self):
        """Регистрация агента при запуске"""
        try:
            response = requests.post(
                f"{self.master_url}/api/agents/register",
                json={
                    "name": self.agent_name,
                    "capabilities": {
                        "platform": sys.platform,
                        "python_version": sys.version
                    }
                },
                timeout=5
            )
            
            if response.status_code in [200, 201]:
                logger.info(f"Agent {self.agent_name} registered successfully")
                return True
            else:
                logger.error(f"Failed to register agent: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error registering agent: {e}")
            return False
    
    def send_heartbeat(self):
        """Отправка heartbeat"""
        try:
            response = requests.post(
                f"{self.master_url}/api/agents/heartbeat",
                json={
                    "agent_name": self.agent_name,
                    "status": "online",
                    "capabilities": {
                        "platform": sys.platform,
                        "python_version": sys.version
                    }
                },
                timeout=5
            )
            
            if response.status_code == 200:
                logger.debug(f"Heartbeat sent for {self.agent_name}")
            else:
                logger.warning(f"Heartbeat failed: {response.text}")
                
        except Exception as e:
            logger.warning(f"Error sending heartbeat: {e}")
    
    def run(self):
        """Запуск периодической отправки heartbeat"""
        # Сначала регистрируемся
        self.register()
        
        # Затем отправляем heartbeat периодически
        while self.running:
            self.send_heartbeat()
            time.sleep(settings.AGENT_HEARTBEAT_INTERVAL)
    
    def stop(self):
        """Остановка heartbeat"""
        self.running = False


def main():
    """Запуск агента"""
    logger.info("Starting Pupsar Agent...")
    
    if not settings.AGENT_NAME:
        logger.warning("AGENT_NAME not set, using auto-generated name")
    
    # Запускаем heartbeat в отдельном потоке
    heartbeat = AgentHeartbeat()
    heartbeat_thread = Thread(target=heartbeat.run, daemon=True)
    heartbeat_thread.start()
    
    logger.info(f"Agent {heartbeat.agent_name} started")
    logger.info("Starting Celery worker...")
    
    # Запускаем Celery worker
    from agent.worker import celery_app
    
    # Используем правильный способ запуска worker
    argv = [
        'worker',
        '--loglevel=' + settings.LOG_LEVEL.upper(),
        '--queues=default',
        '--concurrency=1',
        '--pool=solo',  # Используем solo pool для простоты
    ]
    
    celery_app.worker_main(argv)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Agent stopped by user")
    except Exception as e:
        logger.error(f"Agent crashed: {e}")
        sys.exit(1)

