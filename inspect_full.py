import asyncio
import json
from app.database import connect_db, close_db, get_database

async def inspect_full():
    await connect_db()
    db = get_database()
    call = await db["calls"].find_one({"raw_payload": {"$exists": True}})
    if call:
        print("RAW PAYLOAD KEYS:", call.get("raw_payload", {}).keys())
        print("\nDATA_COLLECTION:", json.dumps(call.get("raw_payload", {}).get("data_collection"), indent=2))
        print("\nANALYSIS:", json.dumps(call.get("raw_payload", {}).get("analysis"), indent=2))
    await close_db()

if __name__ == "__main__":
    asyncio.run(inspect_full())
