from fastapi import APIRouter, status
from uuid import uuid4

from app.schemas.category import CategorySchema, CategoryCreateSchema, CategoryDeleteSchema, CategoryUpdateSchema

categories: list[CategorySchema] = []

router = APIRouter(prefix="/categories", tags=["categories"])

@router.get("")
def get_categories() -> list[CategorySchema]:
    return categories

@router.post("", status_code=status.HTTP_201_CREATED)
def create_category(category: CategoryCreateSchema):
    categories.append(CategorySchema(id = str(uuid4()), name = category.name))

@router.patch("/{id}", status_code=status.HTTP_200_OK)
def update_category(id: str, new_category: CategoryUpdateSchema):
    for category in categories:
        if category.id == id:
            category.name = new_category.name

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(id: str):
    for category in categories:
        if category.id == id:
            categories.remove(category)
