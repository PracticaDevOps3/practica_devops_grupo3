import mongomock
import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(monkeypatch):
    # Colección en memoria, nueva en cada test. No necesita MongoDB levantado.
    monkeypatch.setattr(main, "collection", mongomock.MongoClient().db.students)
    with TestClient(main.app) as test_client:
        yield test_client