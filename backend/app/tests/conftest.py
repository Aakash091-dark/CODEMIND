import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.core.database import clear_database_caches, get_engine
from app.main import app
from app.models.base import Base


@pytest.fixture
def client(tmp_path, monkeypatch) -> TestClient:
    database_path = (tmp_path / "codemind-test.db").as_posix()
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{database_path}")
    monkeypatch.setenv(
        "CODEMIND_SECRET_KEY",
        "test-only-signing-key-with-at-least-32-characters",
    )
    get_settings.cache_clear()
    clear_database_caches()
    Base.metadata.create_all(get_engine())

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        clear_database_caches()
        get_settings.cache_clear()
