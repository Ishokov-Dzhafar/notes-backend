from sqlalchemy.orm import Mapped

from app.db.base import BaseBD


class CategoryORM(BaseBD):
    __tablename__ = "categories"

    name: Mapped[str]
