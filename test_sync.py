import asyncio
from app.config import settings
from app.elevenlabs.client import get_conversations
from app.webhooks.service import handle_elevenlabs_webhook

AGENTS = {
    settings.elevenlabs_agent_id_fedfina: "fedfina",
}

async def sync():
    for agent_id, client_id in AGENTS.items():
        res = await get_conversations(agent_id)
        conversations = res.get("conversations", [])
        if conversations:
            conv_id = conversations[0].get("conversation_id")
            print(f"Testing with: {conv_id}")
            payload = {"conversation_id": conv_id, "client_id": client_id}
            await handle_elevenlabs_webhook(payload)

if __name__ == "__main__":
    asyncio.run(sync())
