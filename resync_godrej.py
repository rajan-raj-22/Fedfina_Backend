"""
Re-sync all existing Fedfina agent calls to refresh data_points from the
corrected extraction logic (reads from analysis.data_collection_results).
"""
import asyncio
from app.database import connect_db, get_database
from app.elevenlabs.service import fetch_full_conversation
from app.config import settings
from datetime import datetime, timezone

async def main():
    await connect_db()
    db = get_database()

    calls = await db["calls"].find(
        {"agent_id": settings.elevenlabs_agent_id_godrej}
    ).to_list(None)

    print(f"Re-processing {len(calls)} Godrej agent calls...")

    updated = 0
    for call in calls:
        cid = call.get("conversation_id")
        if not cid:
            continue

        try:
            full_data = await fetch_full_conversation(cid)
            dp = full_data["data_points"]

            await db["calls"].update_one(
                {"_id": call["_id"]},
                {"$set": {
                    **dp,
                    "transcript": full_data["transcript"],
                    "transcript_summary": full_data.get("transcript_summary"),
                    "call_summary_title": full_data.get("call_summary_title"),
                    "updated_at": datetime.now(timezone.utc),
                }}
            )
            updated += 1
            print(f"  ✓ {cid[:20]}... | customer: {dp.get('customer_name')} | outcome: {dp.get('call_outcome')}")
        except Exception as e:
            print(f"  ✗ {cid[:20]}... Error: {e}")

    print(f"\nDone! Re-processed {updated}/{len(calls)} calls.")

if __name__ == "__main__":
    asyncio.run(main())
