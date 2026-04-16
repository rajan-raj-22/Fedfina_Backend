import asyncio
from app.database import connect_db, close_db, get_database
from app.config import settings

async def fix_client_ids():
    await connect_db()
    db = get_database()
    
    # Godrej calls
    godrej_agent = settings.elevenlabs_agent_id_godrej
    res1 = await db["calls"].update_many(
        {"raw_payload.agent_id": godrej_agent},
        {"$set": {"client_id": "godrej"}}
    )
    print(f"Updated {res1.modified_count} calls to 'godrej'")
    
    await close_db()

if __name__ == "__main__":
    asyncio.run(fix_client_ids())
