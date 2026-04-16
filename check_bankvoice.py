import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import certifi
from app.config import settings

async def check_bankvoice():
    client = AsyncIOMotorClient(settings.mongodb_uri, tlsCAFile=certifi.where())
    db = client["bankvoice"]
    users = await db["users"].find({}).to_list(length=100)
    print(f"Users in 'bankvoice' DB:")
    for u in users:
        print(f" - Email: {u.get('email')}, Client: {u.get('client_id')}, Created: {u['_id'].generation_time}")
    client.close()

if __name__ == "__main__":
    asyncio.run(check_bankvoice())
