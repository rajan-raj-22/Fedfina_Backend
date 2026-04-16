import httpx
from app.config import settings

BASE = settings.elevenlabs_api_base
HEADERS = {
    "xi-api-key": settings.elevenlabs_api_key,
    "Content-Type": "application/json",
}


async def get_conversation(conversation_id: str) -> dict:
    """Fetch full conversation record from ElevenLabs API."""
    url = f"{BASE}/v1/convai/conversations/{conversation_id}"
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, headers=HEADERS)
        response.raise_for_status()
        return response.json()

async def get_conversations(agent_id: str) -> dict:
    """Fetch paginated conversations for a specific agent from ElevenLabs."""
    url = f"{BASE}/v1/convai/conversations?agent_id={agent_id}"
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, headers=HEADERS)
        response.raise_for_status()
        return response.json()


async def get_audio_url(conversation_id: str) -> str | None:
    """Fetch signed audio URL from the dedicated ElevenLabs audio endpoint."""
    url = f"{BASE}/v1/convai/conversations/{conversation_id}/audio"
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, headers=HEADERS)
        if response.status_code == 200:
            try:
                data = response.json()
                return data.get("audio_url") or data.get("url")
            except Exception:
                # If it's returning raw audio binary, we shouldn't parse it as JSON.
                # Just return the direct API endpoint for the frontend to play it.
                return url
        return None


async def initiate_outbound_call(phone_number: str, agent_id: str) -> dict:
    """
    Initiate an outbound call via ElevenLabs Conversational AI.
    The agent will call the customer's phone number.
    """
    url = f"{BASE}/v1/convai/twilio/outbound-call"
    payload = {
        "agent_id": agent_id,
        "agent_phone_number_id": settings.elevenlabs_phone_number_id,
        "to_number": phone_number,
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, headers=HEADERS, json=payload)
        response.raise_for_status()
        return response.json()
