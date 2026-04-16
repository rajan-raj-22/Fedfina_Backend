"""
Sync latest calls from ElevenLabs for the new Godrej agent directly into the database.
Run this once locally to pull today's test calls without needing to use the UI button.
"""
import asyncio
from app.database import connect_db, get_database
from app.calls.service import sync_conversations

async def main():
    await connect_db()
    print("Starting sync for Godrej agent...")
    result = await sync_conversations(client_id="godrej")
    print(f"\nSync complete! {result['synced_count']} new calls pulled from ElevenLabs.")
    
    # Show summary
    db = get_database()
    from app.config import settings
    count = await db["calls"].count_documents({"agent_id": settings.elevenlabs_agent_id_godrej})
    print(f"Total calls in DB for new Godrej agent: {count}")

if __name__ == "__main__":
    asyncio.run(main())
