from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.categories import router as categories_router
from app.api.routes.tasks import router as tasks_router
from app.db.base import BaseBD
from app.db.session import engine


@asynccontextmanager
async def lifespan(_: FastAPI):
    print('Запуск приложения')
    BaseBD.metadata.create_all(bind=engine)
    yield
    print("Выключение приложения")


app = FastAPI(lifespan=lifespan)
app.include_router(categories_router)
app.include_router(tasks_router)
