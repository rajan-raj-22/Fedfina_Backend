"""
Inspect the raw data_collection structure from a real conversation.
This will show us exactly what fields ElevenLabs is returning.
"""
import asyncio
import json
from app.database import connect_db, get_database
from app.elevenlabs.client import get_conversation
from app.config import settings

async def main():
    await connect_db()
    db = get_database()
    
    # Get a sample synced call for the new Fedfina agent
    call = await db["calls"].find_one({"agent_id": settings.elevenlabs_agent_id_fedfina})
    if not call:
        print("No calls found for the new Fedfina agent")
        return
        
    conversation_id = call.get("conversation_id")
    print(f"Inspecting conversation: {conversation_id}")
    print(f"Current customer_name in DB: {call.get('customer_name')}")
    print()
    
    # Fetch raw data from ElevenLabs
    raw = await get_conversation(conversation_id)
    
    print("=== data_collection field ===")
    dc = raw.get("data_collection") or {}
    print(json.dumps(dc, indent=2, default=str))
    
    print("\n=== analysis field ===")
    analysis = raw.get("analysis") or {}
    print(json.dumps(analysis, indent=2, default=str))
    
    print("\n=== metadata field ===")
    metadata = raw.get("metadata") or {}
    print(json.dumps(metadata, indent=2, default=str))

if __name__ == "__main__":
    asyncio.run(main())
