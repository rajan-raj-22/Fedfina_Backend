import asyncio
from app.database import connect_db, close_db, get_database

async def check_stats():
    await connect_db()
    db = get_database()
    
    outcomes = await db["calls"].distinct("call_outcome")
    print(f"Outcomes in DB: {outcomes}")
    
    clients = await db["calls"].distinct("client_id")
    print(f"Clients in DB: {clients}")
    
    # Check a few specific calls for their outcome
    async for call in db["calls"].find({"call_outcome": {"$ne": None}}).limit(5):
        print(f"Call {call['_id']} outcome: {call.get('call_outcome')}")
        
    await close_db()

if __name__ == "__main__":
    asyncio.run(check_stats())
