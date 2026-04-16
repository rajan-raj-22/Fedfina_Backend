import asyncio
import json
from app.database import connect_db, close_db, get_database

async def check_empty_transcripts():
    await connect_db()
    db = get_database()
    # Find calls where transcript has agent messages with empty/short message
    async for call in db["calls"].find({}).sort("created_at", -1).limit(5):
        print(f"\nCall ID: {call.get('call_id')}")
        transcript = call.get("raw_payload", {}).get("transcript", [])
        for i, t in enumerate(transcript):
            if t.get("role") == "agent":
                msg = t.get("message")
                orig = t.get("original_message")
                text = t.get("text")
                if not msg or len(str(msg).strip()) == 0:
                    print(f"Index {i} (Agent) is empty!")
                    print(f"Full object: {json.dumps(t, indent=2)}")
    await close_db()

if __name__ == "__main__":
    asyncio.run(check_empty_transcripts())
