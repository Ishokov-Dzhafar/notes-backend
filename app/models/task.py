from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseBD


class TaskORM(BaseBD):
    __tablename__ = "tasks"

    title: Mapped[str]
    completed: Mapped[bool] = mapped_column(default=False)
    category_id: Mapped[str | None] = mapped_column(default=None)
