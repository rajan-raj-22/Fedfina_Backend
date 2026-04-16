import asyncio
import json
from bson import json_util
from app.database import connect_db, close_db, get_database

async def test():
    await connect_db()
    db = get_database()
    doc = await db["calls"].find_one({"transcript": {"$type": "array", "$not": {"$size": 0}}})
    if doc:
        print("RAW PAYLOAD KEYS:", doc["raw_payload"].keys())
        if "transcript" in doc["raw_payload"]:
            print("RAW TRANSCRIPT LENGTH:", len(doc["raw_payload"]["transcript"]))
            print("FIRST 3 MESSAGES:")
            print(json.dumps(doc["raw_payload"]["transcript"][:3], indent=2))
        else:
            print("No 'transcript' found in raw_payload")
            
        print("\nSTORED TRANSCRIPT LENGTH:", len(doc["transcript"]))
    await close_db()

if __name__ == "__main__":
    asyncio.run(test())
