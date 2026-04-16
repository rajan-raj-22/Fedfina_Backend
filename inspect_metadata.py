import asyncio
import json
from app.database import connect_db, close_db, get_database

async def inspect():
    await connect_db()
    db = get_database()
    call = await db["calls"].find_one({"raw_payload": {"$exists": True}})
    if call:
        print("METADATA:", json.dumps(call.get("raw_payload", {}).get("metadata"), indent=2))
    await close_db()

if __name__ == "__main__":
    asyncio.run(inspect())
