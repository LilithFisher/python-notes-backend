import logging
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.auth.models import User
from app.categories.models import Category
from app.notes.models import Note
from app.notes.schemas import NoteCreate, NoteUpdate
from app.celery_app import process_new_note_task

logger = logging.getLogger(__name__)


def _validate_category(db: Session, category_id: int | None, user_id: int) -> None:
    if category_id is not None:
        category = (
            db.query(Category)
            .filter(Category.id == category_id, Category.user_id == user_id)
            .first()
        )
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Указанная категория не найдена"
            )


def create_note(db: Session, note_data: NoteCreate, current_user: User) -> Note:
    _validate_category(db, note_data.category_id, current_user.id)

    new_note = Note(
        title=note_data.title,
        content=note_data.content,
        category_id=note_data.category_id,
        user_id=current_user.id,
    )
    db.add(new_note)
    db.commit()
    db.refresh(new_note)

    # Запуск фоновой задачи через Celery
    try:
        process_new_note_task.delay(
            user_email=current_user.email,
            note_id=new_note.id,
            title=new_note.title,
            content=new_note.content,
        )
    except Exception as exc:
        logger.warning(f"Не удалось поставить задачу Celery в очередь: {exc}")

    return new_note


def get_user_notes(db: Session, user_id: int, category_id: int | None = None) -> list[Note]:
    query = db.query(Note).filter(Note.user_id == user_id)
    if category_id is not None:
        query = query.filter(Note.category_id == category_id)
    return query.order_by(Note.created_at.desc()).all()


def get_note_by_id(db: Session, note_id: int, user_id: int) -> Note:
    note = db.query(Note).filter(Note.id == note_id, Note.user_id == user_id).first()
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заметка не найдена"
        )
    return note


def update_note(db: Session, note_id: int, note_data: NoteUpdate, user_id: int) -> Note:
    note = get_note_by_id(db, note_id, user_id)
    update_fields = note_data.model_dump(exclude_unset=True)

    if "category_id" in update_fields:
        _validate_category(db, update_fields["category_id"], user_id)

    for key, value in update_fields.items():
        setattr(note, key, value)

    db.commit()
    db.refresh(note)
    return note


def delete_note(db: Session, note_id: int, user_id: int) -> None:
    note = get_note_by_id(db, note_id, user_id)
    db.delete(note)
    db.commit()
