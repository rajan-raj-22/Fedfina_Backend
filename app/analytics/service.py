from datetime import datetime, timezone, timedelta
from app.database import get_database


def get_base_filter(client_id: str = None) -> dict:
    from app.config import settings
    base_filter = {}
    if client_id == "fedfina":
        base_filter["agent_id"] = settings.elevenlabs_agent_id_fedfina
    elif client_id:
        base_filter["client_id"] = client_id
    else:
        # Default fallback
        base_filter["agent_id"] = settings.elevenlabs_agent_id_fedfina
    return base_filter


async def get_summary(client_id: str = None) -> dict:
    db    = get_database()
    now   = datetime.now(timezone.utc)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)

    base_filter = get_base_filter(client_id)

    def f(**extra):
        return {**base_filter, **extra}

    total   = await db["calls"].count_documents(base_filter)
    today_n = await db["calls"].count_documents(f(created_at={"$gte": today}))
    week_n  = await db["calls"].count_documents(f(created_at={"$gte": today - timedelta(days=7)}))
    month_n = await db["calls"].count_documents(f(created_at={"$gte": today - timedelta(days=30)}))

    resolved    = await db["calls"].count_documents(f(call_outcome="Resolved"))
    otp_success = await db["calls"].count_documents(f(otp_verified=True))
    otp_total   = await db["calls"].count_documents(f(otp_verified={"$ne": None}))
    escalated   = await db["calls"].count_documents(f(escalation_triggered=True))

    pipeline = [
        {"$match": base_filter},
        {"$group": {"_id": None, "avg": {"$avg": "$call_duration_seconds"}}},
    ]
    avg_result = await db["calls"].aggregate(pipeline).to_list(1)
    avg_dur    = round(avg_result[0]["avg"]) if avg_result else 0

    return {
        "total_calls":        total,
        "calls_today":        today_n,
        "calls_this_week":    week_n,
        "calls_this_month":   month_n,
        "resolved_rate":      round(resolved    / total     * 100, 1) if total     else 0,
        "otp_success_rate":   round(otp_success / otp_total * 100, 1) if otp_total else 0,
        "escalation_rate":    round(escalated   / total     * 100, 1) if total     else 0,
        "avg_duration_seconds": avg_dur,
    }


async def get_call_volume(days: int, client_id: str = None) -> list:
    db    = get_database()
    now_utc = datetime.now(timezone.utc)
    since = (now_utc - timedelta(days=days-1)).replace(hour=0, minute=0, second=0, microsecond=0)
    
    match = {"created_at": {"$gte": since}}
    match.update(get_base_filter(client_id))

    pipeline = [
        {"$match": match},
        {"$group": {
            "_id":   {"$dateToString": {"format": "%Y-%m-%d", "date": "$created_at"}},
            "count": {"$sum": 1},
        }},
        {"$sort": {"_id": 1}},
        {"$project": {"date": "$_id", "count": 1, "_id": 0}},
    ]
    results = await db["calls"].aggregate(pipeline).to_list(None)
    
    # Fill in missing dates with zero counts
    data_map = {r["date"]: r["count"] for r in results}
    full_data = []
    for i in range(days):
        d = (since + timedelta(days=i)).strftime("%Y-%m-%d")
        full_data.append({"date": d, "count": data_map.get(d, 0)})
        
    return full_data


async def get_outcomes_distribution(client_id: str = None) -> list:
    db    = get_database()
    match = get_base_filter(client_id)

    pipeline = [
        {"$match": match},
        {"$group": {"_id": "$call_outcome", "count": {"$sum": 1}}},
        {"$project": {"outcome": "$_id", "count": 1, "_id": 0}},
        {"$sort": {"count": -1}},
    ]
    return await db["calls"].aggregate(pipeline).to_list(None)


async def get_satisfaction_distribution(client_id: str = None) -> list:
    db    = get_database()
    match = get_base_filter(client_id)

    pipeline = [
        {"$match": match},
        {"$group": {"_id": "$satisfaction_indicator", "count": {"$sum": 1}}},
        {"$project": {"label": "$_id", "count": 1, "_id": 0}},
    ]
    return await db["calls"].aggregate(pipeline).to_list(None)


async def get_query_categories(client_id: str = None) -> list:
    db    = get_database()
    match = {"general_query_category": {"$ne": None}}
    match.update(get_base_filter(client_id))

    pipeline = [
        {"$match": match},
        {"$group": {"_id": "$general_query_category", "count": {"$sum": 1}}},
        {"$project": {"category": "$_id", "count": 1, "_id": 0}},
        {"$sort": {"count": -1}},
    ]
    return await db["calls"].aggregate(pipeline).to_list(None)
