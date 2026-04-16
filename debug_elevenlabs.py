"""
Debug: print exactly what ElevenLabs returns for the Fedfina agent conversations.
"""
import asyncio
import json
from app.database import connect_db
from app.elevenlabs.client import get_conversations
from app.config import settings

async def main():
    await connect_db()
    print(f"Fetching conversations for Fedfina agent: {settings.elevenlabs_agent_id_fedfina}")
    try:
        res = await get_conversations(settings.elevenlabs_agent_id_fedfina)
        print("\nRaw response:")
        print(json.dumps(res, indent=2, default=str))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
