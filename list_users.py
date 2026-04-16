import asyncio
from app.database import connect_db, get_database, close_db
from app.config import settings

async def list_users():
    await connect_db()
    db = get_database()
    print(f"Current Settings Client ID: '{settings.client_id}'")
    users = await db["users"].find({}).to_list(length=100)
    print("Users in DB:")
    for u in users:
        print(f" - Email: {u['email']}, Client: {u.get('client_id')}, Role: {u.get('role')}")
    await close_db()

if __name__ == "__main__":
    asyncio.run(list_users())
