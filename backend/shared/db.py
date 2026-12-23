import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://inventory:inventory@localhost:5433/inventory",
)

engine = create_engine(DATABASE_URL, echo=os.getenv("SQL_ECHO") == "1")
SessionLocal = sessionmaker(bind=engine)
