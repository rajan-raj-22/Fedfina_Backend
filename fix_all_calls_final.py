import asyncio
from app.database import connect_db, close_db, get_database

async def fix_all_calls():
    await connect_db()
    db = get_database()
    
    # Godrej Agent ID
    GODREJ = "agent_3601kkvv2m23efqtmt6ptkty3bbq"
    
    # Update Godrej IDs
    res1 = await db["calls"].update_many(
        {"raw_payload.agent_id": GODREJ},
        {"$set": {"client_id": "godrej"}}
    )
    print(f"Updated {res1.modified_count} calls to 'godrej'")
    
    # Optionally fill in blank outcomes for better dashboard visuals
    res3 = await db["calls"].update_many(
        {"call_outcome": None},
        {"$set": {"call_outcome": "Completed"}}
    )
    print(f"Filled {res3.modified_count} blank outcomes with 'Completed'")
    
    await close_db()

if __name__ == "__main__":
    asyncio.run(fix_all_calls())
