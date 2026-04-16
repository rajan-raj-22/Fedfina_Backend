import asyncio
from app.database import connect_db, close_db, get_database

async def main():
    await connect_db()
    db = get_database()
    result = await db["calls"].delete_many({})
    print(f"Deleted {result.deleted_count} calls.")
    await close_db()

if __name__ == "__main__":
    asyncio.run(main())
