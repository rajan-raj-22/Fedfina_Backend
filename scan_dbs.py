import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import certifi
from app.config import settings

async def list_all_dbs():
    client = AsyncIOMotorClient(settings.mongodb_uri, tlsCAFile=certifi.where())
    dbs = await client.list_database_names()
    print(f"Databases in cluster: {dbs}")
    
    for db_name in dbs:
        db = client[db_name]
        try:
            collections = await db.list_collection_names()
            if "users" in collections:
                count = await db["users"].count_documents({})
                print(f"Database '{db_name}' has {count} users.")
                users = await db["users"].find({}).to_list(length=10)
                for u in users:
                    print(f"  - User: {u.get('email')}, Client: {u.get('client_id')}")
        except Exception as e:
            print(f"Error reading DB {db_name}: {e}")
            
    client.close()

if __name__ == "__main__":
    asyncio.run(list_all_dbs())
