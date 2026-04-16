"""Script to fix any calls in the DB that incorrectly saved the agent name as the customer name."""
import asyncio
from app.database import connect_db, get_database

async def main():
    await connect_db()
    db = get_database()

    # Find all calls where the customer name is unexpectedly set to "Nippon_agent_1_updated"
    bad_calls = await db["calls"].find({
        "customer_name": "Nippon_agent_1_updated"
    }).to_list(None)

    updates = 0
    for call in bad_calls:
        # Re-apply the proper fallback logic
        meta = call.get("metadata", {})
        phone_call = meta.get("phone_call") or {}
        new_name = phone_call.get("to_number") or "Unknown"

        await db["calls"].update_one(
            {"_id": call["_id"]},
            {"$set": {"customer_name": new_name}}
        )
        updates += 1

    print(f"Fixed {updates} calls where customer_name was incorrectly set to the agent name.")

if __name__ == "__main__":
    asyncio.run(main())
