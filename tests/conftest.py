import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

temporary = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = "sqlite:///" + (Path(temporary.name) / "test.db").as_posix()
os.environ["API_KEY"] = "test-only-key-with-at-least-24-characters"

from app.main import Base, app, engine  # noqa: E402


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def headers():
    return {"X-API-Key": os.environ["API_KEY"]}
