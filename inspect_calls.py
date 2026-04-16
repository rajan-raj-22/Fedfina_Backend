import asyncio
import json
from app.database import connect_db, close_db, get_database

async def inspect():
    await connect_db()
    db = get_database()
    async for call in db["calls"].find({}).limit(3):
        print(f"\nID: {call.get('_id')}")
        print(f"Client: {call.get('client_id')}")
        print(f"Agent ID in payload: {call.get('raw_payload', {}).get('agent_id')}")
        print(f"Keys: {list(call.keys())}")
    await close_db()

if __name__ == "__main__":
    asyncio.run(inspect())
