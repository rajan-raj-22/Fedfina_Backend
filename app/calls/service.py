from datetime import datetime, timezone
import logging
from bson import ObjectId
from app.database import get_database
from app.elevenlabs.service import fetch_full_conversation
from app.elevenlabs.client import get_conversations
from app.config import settings

logger = logging.getLogger(__name__)


def serialize(doc: dict) -> dict:
    if doc and "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc


async def list_calls(
    page, limit,
    outcome=None, category=None, customer_name=None,
    client_id=None, date_from=None, date_to=None, search=None,
) -> dict:
    db    = get_database()
    query = {}

    # Filter by agent_id (same logic as analytics) so results always match the configured agent
    if client_id == "fedfina":
        query["agent_id"] = settings.elevenlabs_agent_id_fedfina
    elif client_id:
        query["client_id"] = client_id

    if outcome:       query["call_outcome"]      = outcome
    if category:      query["category_selected"] = category
    if customer_name: query["customer_name"]      = {"$regex": customer_name, "$options": "i"}
    
    # Global search across multiple fields
    if search:
        query["$or"] = [
            {"customer_name": {"$regex": search, "$options": "i"}},
            {"call_id": {"$regex": search, "$options": "i"}},
            {"transcript.message": {"$regex": search, "$options": "i"}},
            {"phone_number": {"$regex": search, "$options": "i"}},
        ]

    if date_from or date_to:
        query["created_at"] = {}
        if date_from: query["created_at"]["$gte"] = datetime.fromisoformat(date_from)
        if date_to:   query["created_at"]["$lte"] = datetime.fromisoformat(date_to)


    total  = await db["calls"].count_documents(query)
    skip   = (page - 1) * limit
    cursor = (
        db["calls"]
        .find(query, {"raw_payload": 0, "transcript": 0})
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )
    calls = [serialize(doc) async for doc in cursor]
    return {
        "calls": calls, "total": total, "page": page,
        "pages": -(-total // limit), "limit": limit,
    }


async def get_call_by_id(call_id: str) -> dict | None:
    db = get_database()
    try:
        oid = ObjectId(call_id)
    except Exception:
        return None
    doc = await db["calls"].find_one({"_id": oid}, {"raw_payload": 0})
    return serialize(doc) if doc else None


async def process_and_save_call(conversation_id: str, payload_agent_id: str = None) -> str:
    """Fetch, process and save a single call to database. Returns inserted_id."""
    db = get_database()
    
    # Idempotency check
    existing = await db["calls"].find_one({"conversation_id": conversation_id})
    if existing:
        return str(existing["_id"])

    try:
        full_data = await fetch_full_conversation(conversation_id)
    except Exception as e:
        logger.error(f"Failed to fetch {conversation_id}: {e}")
        return None

    now = datetime.now(timezone.utc)
    data_points = full_data["data_points"]
    metadata = full_data["metadata"]
    raw_payload = full_data["raw_payload"]
    
    # Map agent_id to client_id
    agent_id = payload_agent_id or raw_payload.get("agent_id") or metadata.get("agent_id")
    if agent_id == settings.elevenlabs_agent_id_fedfina:
        client_id = "fedfina"
    else:
        client_id = "fedfina"

    # Robust customer name fallback: prioritize AI extraction, then phone number, then 'Unknown'.
    # We deliberately do not fallback to agent_name as that misrepresents who the customer is.
    customer_name = (
        data_points.get("customer_name")
        or (metadata.get("phone_call") or {}).get("to_number")
        or "Unknown"
    )

    call_doc = {
        "conversation_id": conversation_id,
        "agent_id": agent_id,
        "client_id": client_id,
        "call_id": data_points.get("call_id") or f"SYNC-{conversation_id[:8]}",
        **data_points,
        "customer_name": customer_name,
        "call_duration_seconds": data_points.get("call_duration_seconds") or metadata.get("call_duration_secs", 0),
        "transcript": full_data["transcript"],
        "transcript_summary": full_data.get("transcript_summary"),
        "call_summary_title": full_data.get("call_summary_title"),
        "audio_url": full_data["audio_url"],
        "raw_payload": raw_payload,
        "created_at": datetime.fromtimestamp(metadata.get("start_time_unix_secs") or now.timestamp(), tz=timezone.utc),
        "updated_at": now,
    }

    result = await db["calls"].insert_one(call_doc)
    return str(result.inserted_id)


async def sync_conversations(client_id: str = None) -> dict:
    """Pull latest conversations from ElevenLabs for all or specific agents."""
    if client_id == "fedfina":
        agents = [settings.elevenlabs_agent_id_fedfina]
    else:
        agents = [settings.elevenlabs_agent_id_fedfina]

    total_synced = 0
    total_skipped = 0
    for agent_id in agents:
        try:
            res = await get_conversations(agent_id)
            conversations = res.get("conversations") or []
        except Exception as e:
            logger.error(f"Failed to fetch conversations for agent {agent_id}: {e}")
            continue

        for c in (conversations or []):
            # Skip calls that never finished — they have no useful data
            if c.get("status") != "done":
                total_skipped += 1
                continue

            cid = c.get("conversation_id")
            if not cid:
                continue

            try:
                inserted = await process_and_save_call(cid, payload_agent_id=agent_id)
                if inserted:
                    total_synced += 1
            except Exception as e:
                logger.error(f"Sync failed for conversation {cid}: {e}", exc_info=True)

    logger.info(f"Sync complete: {total_synced} saved, {total_skipped} skipped")
    return {"status": "success", "synced_count": total_synced, "skipped_count": total_skipped}
