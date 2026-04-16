import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch, MagicMock
from app.main import app

client = TestClient(app)


def test_webhook_missing_conversation_id():
    """Webhook with no conversation_id should return 200 (never let ElevenLabs retry)."""
    with patch("app.webhooks.router.handle_elevenlabs_webhook") as mock_handler:
        mock_handler.return_value = {"inserted_id": None}
        response = client.post(
            "/api/webhooks/elevenlabs",
            json={},
            headers={"x-elevenlabs-signature": ""},
        )
        assert response.status_code == 200


def test_webhook_invalid_signature():
    """When ELEVENLABS_WEBHOOK_SECRET is set, invalid signature returns 401."""
    with patch("app.webhooks.router.settings") as mock_settings:
        mock_settings.elevenlabs_webhook_secret = "real-secret"
        response = client.post(
            "/api/webhooks/elevenlabs",
            json={"conversation_id": "test123"},
            headers={"x-elevenlabs-signature": "badsig"},
        )
        assert response.status_code == 401
