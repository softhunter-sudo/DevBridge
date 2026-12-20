"""Pytest fixtures using mongomock and FastAPI TestClient."""

import mongomock
import pytest
from fastapi.testclient import TestClient

from app.database import init_indexes, set_db
from app.main import create_app


@pytest.fixture(autouse=True)
def mock_db():
    """Provide a clean in-memory mongomock database for every test."""
    client = mongomock.MongoClient()
    db = client["devbridge_test"]
    set_db(db)
    init_indexes(db)
    yield db
    client.close()


@pytest.fixture
def client():
    """Return a FastAPI TestClient."""
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client):
    """Register a test user and return Authorization headers."""
    resp = client.post(
        "/api/auth/register",
        json={
            "name": "Ada Lovelace",
            "email": "ada@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert resp.status_code == 201
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
