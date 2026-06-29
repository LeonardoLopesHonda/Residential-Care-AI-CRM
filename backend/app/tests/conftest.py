import os

import pytest
from sqlalchemy.orm import Session

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["USE_MOCK_LLM"] = "true"

from app.core.config import get_settings
from app.db.models import Base, SessionLocal, engine, init_db

get_settings.cache_clear()


@pytest.fixture(autouse=True)
def setup_database():
    init_db()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db() -> Session:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
