import asyncio
from app.database import connect_db, close_db, get_database

async def fix():
    await connect_db()
    db = get_database()
    cursor = db["calls"].find({})
    async for doc in cursor:
        changed = False
        t = doc.get("transcript", [])
        for item in t:
            if item.get("message") is None:
                item["message"] = ""
                changed = True
            elif not isinstance(item.get("message"), str):
                item["message"] = str(item.get("message"))
                changed = True
            if not isinstance(item.get("role"), str):
                item["role"] = str(item.get("role") or "unknown")
                changed = True
        if changed:
            await db["calls"].update_one({"_id": doc["_id"]}, {"$set": {"transcript": t}})
    
    await close_db()
    print("Fixed DB transcripts.")

if __name__ == "__main__":
    asyncio.run(fix())
