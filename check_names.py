"""Script to check distinct customer names in the database."""
import asyncio
from app.database import connect_db, get_database

async def main():
    await connect_db()
    db = get_database()

    names = await db["calls"].distinct("customer_name")
    print("Distinct customer names in DB:")
    for n in names:
        print(f"  - {n}")

if __name__ == "__main__":
    asyncio.run(main())
