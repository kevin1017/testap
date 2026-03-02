import os
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.main import app
from app.core.deps import get_db
from app.core.config import settings
from app.services.auth_service import ensure_default_admin

# In-memory SQLite with StaticPool ensures all connections share the same database
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# Enable foreign keys for SQLite
@event.listens_for(test_engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(autouse=True)
def mock_scheduler():
    with patch("app.main.scheduler") as mock_sched:
        mock_sched.start = MagicMock()
        mock_sched.shutdown = MagicMock()
        mock_sched.add_job = MagicMock()
        mock_sched.get_job = MagicMock(return_value=None)
        mock_sched.remove_job = MagicMock()
        yield mock_sched


@pytest.fixture(scope="function")
def db():
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    # Patch engine and SessionLocal in main.py so startup event uses test db
    with patch("app.main.engine", test_engine), \
         patch("app.main.SessionLocal", TestingSessionLocal):
        # Ensure storage directories exist for tests
        for subdir in ["datasets", "logs", "reports"]:
            os.makedirs(os.path.join(settings.STORAGE_DIR, subdir), exist_ok=True)
        with TestClient(app, raise_server_exceptions=False) as c:
            yield c
    app.dependency_overrides.clear()


@pytest.fixture
def admin_token(client):
    """Get admin JWT token"""
    response = client.post("/api/v1/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })
    assert response.status_code == 200
    return response.json()["data"]["access_token"]


@pytest.fixture
def auth_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}
