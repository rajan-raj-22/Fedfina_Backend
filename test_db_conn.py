import asyncio
from app.database import connect_db, get_database, close_db

async def test_db():
    try:
        await connect_db()
        db = get_database()
        users_count = await db["users"].count_documents({})
        calls_count = await db["calls"].count_documents({})
        print(f"Connection SUCCESS!")
        print(f"Users in DB: {users_count}")
        print(f"Calls in DB: {calls_count}")
        
        # List users just to check
        async for user in db["users"].find({}):
            print(f"Found User: {user.get('email')} (Client: {user.get('client_id')})")
            
    except Exception as e:
        print(f"Connection FAILED: {e}")
    finally:
        await close_db()

if __name__ == "__main__":
    asyncio.run(test_db())
