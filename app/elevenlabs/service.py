from app.elevenlabs.client import get_conversation, get_audio_url


def extract_data_points(data_collection_results: dict) -> dict:
    """
    Extract all data points from ElevenLabs analysis.data_collection_results.
    Each key maps to {data_collection_id, value, ...}.
    Falls back to top-level data_collection dict if analysis results are missing.
    """
    dc = data_collection_results or {}

    def val(key, default=None):
        field = dc.get(key)
        if field is None:
            return default
        if isinstance(field, dict):
            v = field.get("value")
            # ElevenLabs sometimes returns the string "null" for null values
            if v == "null" or v is None:
                return default
            return v
        if field == "null" or field == "":
            return default
        return field

    return {
        "call_id":                       val("call_id"),
        "customer_name":                 val("customer_name"),
        "customer_found":                val("customer_found", False),
        "customer_id":                   val("customer_id"),
        "category_selected":             val("category_selected"),
        "language_used":                 val("language_used", "English"),
        "call_outcome":                  val("call_outcome"),
        "satisfaction_indicator":        val("satisfaction_indicator"),
        "call_duration_seconds":         val("call_duration_seconds", 0),
        "closing_delivered":             val("closing_delivered", False),
        "otp_verified":                  val("otp_verified"),
        "otp_attempts":                  val("otp_attempts"),
        "otp_failure_reason":            val("otp_failure_reason"),
        "application_status_requested":  val("application_status_requested", False),
        "application_type":              val("application_type"),
        "application_current_status":    val("application_current_status"),
        "application_data_retrieved":    val("application_data_retrieved", False),
        "transaction_status_requested":  val("transaction_status_requested", False),
        "transactions_found":            val("transactions_found", 0),
        "transaction_1_type":            val("transaction_1_type"),
        "transaction_1_amount":          val("transaction_1_amount", 0),
        "transaction_1_status":          val("transaction_1_status"),
        "transaction_2_type":            val("transaction_2_type"),
        "transaction_2_amount":          val("transaction_2_amount", 0),
        "transaction_2_status":          val("transaction_2_status"),
        "transaction_data_retrieved":    val("transaction_data_retrieved", False),
        "general_query_category":        val("general_query_category"),
        "query_answered_from_kb":        val("query_answered_from_kb"),
        "personal_data_requested":       val("personal_data_requested", False),
        "transferred_to_secure":         val("transferred_to_secure", False),
        "total_queries_asked":           val("total_queries_asked", 0),
        "escalation_triggered":          val("escalation_triggered", False),
        "escalation_reason":             val("escalation_reason"),
    }


def extract_transcript(raw_transcript) -> list[dict]:
    """Normalise ElevenLabs transcript to a flat list of message dicts."""
    if not raw_transcript:
        return []
    if isinstance(raw_transcript, list):
        res = []
        for t in raw_transcript:
            msg = t.get("original_message")
            if not msg or msg == "...":
                msg = t.get("message")
            if msg and str(msg).strip() not in ["", "..."]:
                res.append({
                    "role": str(t.get("role") or "unknown"),
                    "message": str(msg).strip(),
                    "time_in_call_secs": float(t.get("time_in_call_secs") or 0),
                })
        return res
    if isinstance(raw_transcript, str):
        return [{"role": "full", "message": raw_transcript, "time_in_call_secs": 0}]
    return []


async def fetch_full_conversation(conversation_id: str) -> dict:
    """Fetch, parse and return complete conversation data from ElevenLabs."""
    raw = await get_conversation(conversation_id)

    raw_transcript = raw.get("transcript") or []
    metadata       = raw.get("metadata") or {}
    analysis       = raw.get("analysis") or {}

    # Primary source: analysis.data_collection_results (dict keyed by field name)
    data_collection_results = analysis.get("data_collection_results") or {}

    # Fallback: top-level data_collection (older webhook format — may be a list or dict)
    if not data_collection_results:
        raw_dc = raw.get("data_collection")
        if isinstance(raw_dc, list):
            # Convert list [{data_collection_id, value, ...}] → dict
            data_collection_results = {item["data_collection_id"]: item for item in raw_dc if item.get("data_collection_id")}
        elif isinstance(raw_dc, dict):
            data_collection_results = raw_dc

    audio_url = (
        raw.get("audio_url")
        or raw.get("recording_url")
        or await get_audio_url(conversation_id)
    )

    data_points = extract_data_points(data_collection_results)

    # If customer_name is still missing, try context from metadata/transcript summary
    if not data_points.get("customer_name"):
        summary = analysis.get("transcript_summary", "") or ""
        # Don't use agent name as customer name fallback — leave as None
        data_points["customer_name"] = None

    return {
        "data_points": data_points,
        "transcript":  extract_transcript(raw_transcript),
        "transcript_summary": analysis.get("transcript_summary"),
        "call_summary_title": analysis.get("call_summary_title"),
        "audio_url":   audio_url,
        "metadata":    metadata,
        "raw_payload": raw,
    }

