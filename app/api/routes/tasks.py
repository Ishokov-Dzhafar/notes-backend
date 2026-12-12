from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.category import CategoryORM
from app.models.task import TaskORM
from app.schemas.task import TaskSchema, TaskCreateSchema, TaskUpdateSchema


router = APIRouter()
tasks: list[TaskSchema] = []


def task_orm_to_model(task_orm: TaskORM) -> TaskSchema:
    return TaskSchema(
        id=task_orm.id,
        title=task_orm.title,
        completed=task_orm.completed,
        category_id=task_orm.category_id,
    )


@router.get("/tasks")
def read_tasks(db: Session = Depends(get_db)) -> list[TaskSchema]:
    tasks_from_db = db.scalars(select(TaskORM)).all()
    return [task_orm_to_model(task) for task in tasks_from_db]


@router.post("/tasks", status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreateSchema, db: Session = Depends(get_db)) -> TaskSchema:
    if payload.category_id is not None and db.get(CategoryORM, payload.category_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    new_task = TaskORM(title=payload.title, completed=False, category_id=payload.category_id)
    db.add(new_task)
    db.commit()
    return task_orm_to_model(new_task)


def get_task_by_id(task_id: str, db: Session = Depends(get_db)) -> TaskORM | None:
    return db.get(TaskORM, TaskORM.id == task_id)


@router.patch("/tasks/{task_id}")
def update_task(task_id: str, new_task: TaskUpdateSchema, db: Session = Depends(get_db)) -> TaskSchema:
    task = db.get(TaskORM, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if new_task.category_id is not None and db.get(CategoryORM, new_task.category_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    if "category_id" in new_task.model_fields_set:
        task.category_id = new_task.category_id
    if new_task.title is not None:
        task.title = new_task.title
    if new_task.completed is not None:
        task.completed = new_task.completed
    db.commit()
    return task_orm_to_model(task)


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str, db: Session = Depends(get_db)):
    task = get_task_by_id(task_id, db)
    db.delete(task)
    db.commit()
