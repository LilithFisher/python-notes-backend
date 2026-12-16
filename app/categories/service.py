from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.categories.models import Category
from app.categories.schemas import CategoryCreate


def create_category(db: Session, category_data: CategoryCreate, user_id: int) -> Category:
    new_category = Category(name=category_data.name, user_id=user_id)
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    return new_category


def get_user_categories(db: Session, user_id: int) -> list[Category]:
    return db.query(Category).filter(Category.user_id == user_id).all()


def get_category_by_id(db: Session, category_id: int, user_id: int) -> Category:
    category = (
        db.query(Category)
        .filter(Category.id == category_id, Category.user_id == user_id)
        .first()
    )
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Категория не найдена"
        )
    return category


def delete_category(db: Session, category_id: int, user_id: int) -> None:
    category = get_category_by_id(db, category_id, user_id)
    db.delete(category)
    db.commit()
