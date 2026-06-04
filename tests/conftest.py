import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage
from app.websocket_manager import room_manager


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def clean_storage():
    """Очищаем хранилище и комнаты перед каждым тестом."""
    storage.clear()
    room_manager._rooms.clear()
    yield
    storage.clear()
    room_manager._rooms.clear()


# Удобные заголовки
USER = {"X-User-Id": "10"}
OTHER_USER = {"X-User-Id": "20"}
ADMIN = {"X-User-Id": "1", "X-User-Role": "admin"}
