import time
import logging
from celery import Celery
from app.config import settings

logger = logging.getLogger(__name__)

celery_app = Celery(
    "notes_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)


@celery_app.task(name="process_new_note_task")
def process_new_note_task(user_email: str, note_id: int, title: str, content: str) -> dict:
    # Имитация длительной фоновой обработки (например, отправка email-уведомления или индексация)
    time.sleep(3)
    word_count = len(content.split())
    message = (
        f"[CELERY NOTIFICATION] Пользователю {user_email} отправлено уведомление: "
        f"заметка #{note_id} «{title}» успешно сохранена (слов: {word_count})."
    )
    logger.info(message)
    print(message)
    return {"note_id": note_id, "word_count": word_count, "status": "notified"}
