import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.storage import store


@pytest.fixture(autouse=True)
def reset_store():
    """Every test starts and ends with a clean in-memory store."""
    store.reset()
    yield
    store.reset()


@pytest.fixture
def client():
    return TestClient(app)