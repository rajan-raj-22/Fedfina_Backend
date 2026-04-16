import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import certifi
from app.config import settings
from datetime import datetime, timedelta

async def find_recent_users():
    client = AsyncIOMotorClient(settings.mongodb_uri, tlsCAFile=certifi.where())
    dbs = await client.list_database_names()
    print(f"Scanning cluster for users...")
    
    for db_name in dbs:
        db = client[db_name]
        try:
            collections = await db.list_collection_names()
            if "users" in collections:
                # Some users might not have a timestamp, but we can look at the _id (ObjectId)
                users = await db["users"].find({}).to_list(length=100)
                if users:
                    print(f"\nDB: {db_name} ({len(users)} users)")
                    for u in users:
                        # Convert ObjectId timestamp
                        ts = u['_id'].generation_time
                        print(f" - {u.get('email')} ({u.get('client_id')}) [Created: {ts.strftime('%Y-%m-%d %H:%M:%S')}]")
        except Exception:
            pass
            
    client.close()

if __name__ == "__main__":
    asyncio.run(find_recent_users())
