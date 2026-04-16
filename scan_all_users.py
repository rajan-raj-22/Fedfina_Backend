import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import certifi
from app.config import settings

async def find_all_users_everywhere():
    client = AsyncIOMotorClient(settings.mongodb_uri, tlsCAFile=certifi.where())
    dbs = await client.list_database_names()
    
    for db_name in dbs:
        db = client[db_name]
        try:
            cols = await db.list_collection_names()
            if "users" in cols:
                users = await db["users"].find({}).to_list(length=100)
                if users:
                    print(f"\n--- DB: {db_name} ---")
                    for u in users:
                        print(f"Email: {u.get('email')}, Client: {u.get('client_id')}, Created: {u['_id'].generation_time}")
        except:
            pass
    client.close()

if __name__ == "__main__":
    asyncio.run(find_all_users_everywhere())
