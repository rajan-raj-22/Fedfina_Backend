import asyncio
import json
from app.database import connect_db, close_db, get_database

async def test():
    await connect_db()
    db = get_database()
    doc = await db["calls"].find_one({"raw_payload.analysis": {"$exists": True}})
    if doc:
        print("ANALYSIS CONTENT:")
        print(json.dumps(doc["raw_payload"]["analysis"], indent=2))
    else:
        print("No 'analysis' found in raw_payload")
    await close_db()

if __name__ == "__main__":
    asyncio.run(test())
