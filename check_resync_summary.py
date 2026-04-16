import asyncio
import json
from app.database import connect_db, close_db, get_database

async def test():
    await connect_db()
    db = get_database()
    doc = await db["calls"].find_one({"transcript_summary": {"$exists": True, "$ne": None}})
    if doc:
        print("SUMMARY FOUND!")
        print(f"Title: {doc.get('call_summary_title')}")
        print(f"Summary: {doc.get('transcript_summary')}")
    else:
        print("No summary found in DB documents.")
    await close_db()

if __name__ == "__main__":
    asyncio.run(test())
