import asyncio
from app.database import get_database, connect_db

async def repair_and_check():
    await connect_db()
    db = get_database()
    calls = await db["calls"].find({}).to_list(None)
    
    print(f"Total calls in DB: {len(calls)}")
    
    updates = 0
    for call in calls:
        agent_id = call.get("agent_id")
        if not agent_id:
            # Try to extract from raw_payload
            raw = call.get("raw_payload", {})
            agent_id = raw.get("agent_id") or call.get("metadata", {}).get("agent_id")
            if agent_id:
                await db["calls"].update_one(
                    {"_id": call["_id"]},
                    {"$set": {"agent_id": agent_id}}
                )
                updates += 1
                
    print(f"Updated {updates} calls with missing agent_id field.")
    
    # Check distribution of agents
    pipeline = [
        {"$group": {"_id": "$agent_id", "count": {"$sum": 1}, "latest_call": {"$max": "$created_at"}}}
    ]
    stats = await db["calls"].aggregate(pipeline).to_list(None)
    print("\nCalls by Agent ID:")
    for s in stats:
        print(f"Agent: {s['_id']} | Total: {s['count']} | Latest: {s['latest_call']}")

if __name__ == "__main__":
    asyncio.run(repair_and_check())
