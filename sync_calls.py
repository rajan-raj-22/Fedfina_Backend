import asyncio
import sys
import logging
from app.config import settings
from app.database import connect_db, close_db
from app.elevenlabs.client import get_conversations
from app.webhooks.service import handle_elevenlabs_webhook

logging.basicConfig(level=logging.INFO)

AGENTS = {
    settings.elevenlabs_agent_id_fedfina: "fedfina",
}

async def sync():
    await connect_db()
    for agent_id, client_id in AGENTS.items():
        logging.info(f"Syncing agent {agent_id} for client {client_id}...")
        try:
            res = await get_conversations(agent_id)
            conversations = res.get("conversations", [])
            logging.info(f"Found {len(conversations)} conversations.")
            for c in conversations:
                conv_id = c.get("conversation_id")
                payload = {"conversation_id": conv_id, "client_id": client_id}
                await handle_elevenlabs_webhook(payload)
                await asyncio.sleep(1) # avoid rate limits
        except Exception as e:
            logging.error(f"Failed syncing {agent_id}: {e}")
    await close_db()

if __name__ == "__main__":
    asyncio.run(sync())
