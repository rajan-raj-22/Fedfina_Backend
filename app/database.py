import certifi
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client: AsyncIOMotorClient = None


async def connect_db():
    global client
    client = AsyncIOMotorClient(settings.mongodb_uri, tlsCAFile=certifi.where())
    await client.admin.command("ping")
    print(f"[DB] Connected to MongoDB: {settings.mongodb_db_name}")


async def close_db():
    global client
    if client:
        client.close()


def get_database():
    return client[settings.mongodb_db_name]


async def create_indexes():
    db = get_database()
    await db["calls"].create_index([("created_at", -1)])
    await db["calls"].create_index([("customer_name", 1)])
    await db["calls"].create_index([("call_outcome", 1)])
    await db["calls"].create_index([("client_id", 1)])
    await db["calls"].create_index(
        [("conversation_id", 1)], unique=True, sparse=True
    )
    # User indexes
    await db["users"].create_index([("email", 1)], unique=True)
    await db["fedfina_users"].create_index([("email", 1)], unique=True)
    
    print("[DB] Indexes ready")
