import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+psycopg://postgres:admin@127.0.0.1:15432/postgres"
)
engine = create_engine(DATABASE_URL)
session_local = sessionmaker(bind=engine)

def get_db():
    db = session_local()
    try:
        yield db
    finally:
        db.close()
