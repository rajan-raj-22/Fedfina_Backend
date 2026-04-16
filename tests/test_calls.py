import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch, MagicMock
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "app" in data


def test_login_invalid_credentials():
    with patch("app.auth.router.get_database") as mock_db:
        mock_collection = MagicMock()
        mock_collection.find_one = AsyncMock(return_value=None)
        mock_db.return_value.__getitem__ = MagicMock(return_value=mock_collection)
        response = client.post(
            "/api/auth/login",
            json={"email": "bad@test.com", "password": "wrong"},
        )
        assert response.status_code == 401


def test_calls_requires_auth():
    response = client.get("/api/calls")
    assert response.status_code == 403


def test_analytics_summary_requires_auth():
    response = client.get("/api/analytics/summary")
    assert response.status_code == 403
