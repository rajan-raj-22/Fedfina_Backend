import logging
from datetime import datetime, timezone
from app.database import get_database
from app.elevenlabs.service import fetch_full_conversation

from app.calls.service import process_and_save_call

logger = logging.getLogger(__name__)


async def handle_elevenlabs_webhook(payload: dict) -> dict:
    """
    1. Receive ElevenLabs post-call webhook (contains conversation_id)
    2. Process and save calling centralized service
    """
    conversation_id = payload.get("conversation_id")
    agent_id = payload.get("agent_id")

    if not conversation_id:
        logger.warning("Webhook missing conversation_id")
        return {"inserted_id": None}

    inserted_id = await process_and_save_call(conversation_id, payload_agent_id=agent_id)
    return {"inserted_id": inserted_id}
