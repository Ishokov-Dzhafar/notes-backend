from fastapi import APIRouter, status, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.category import CategoryORM
from app.schemas.category import CategorySchema, CategoryCreateSchema, CategoryDeleteSchema, CategoryUpdateSchema

router = APIRouter(prefix="/categories", tags=["categories"])

@router.get("")
def get_categories(db: Session = Depends(get_db)) -> list[CategorySchema]:
    return [CategorySchema(id=c.id, name=c.name) for c in db.scalars(select(CategoryORM)).all()]

@router.post("", status_code=status.HTTP_201_CREATED)
def create_category(category: CategoryCreateSchema, db: Session = Depends(get_db)):
    db.add(CategoryORM(name=category.name))
    db.commit()

@router.patch("/{id}", status_code=status.HTTP_200_OK)
def update_category(id: str, new_category: CategoryUpdateSchema, db: Session = Depends(get_db)):
    category = db.get(CategoryORM, id)
    if category is not None:
        category.name = new_category.name
        db.commit()

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(id: str, db: Session = Depends(get_db)):
    category = db.get(CategoryORM, id)
    if category is not None:
        db.delete(category)
        db.commit()
