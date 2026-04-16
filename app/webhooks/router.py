import hmac
import hashlib
import logging
from fastapi import APIRouter, Request, HTTPException, Header
from app.config import settings
from app.webhooks.service import handle_elevenlabs_webhook

logger = logging.getLogger(__name__)
router = APIRouter()


def verify_signature(body: bytes, signature: str) -> bool:
    if not settings.elevenlabs_webhook_secret:
        return True  # Skip verification if secret not configured
    expected = hmac.new(
        settings.elevenlabs_webhook_secret.encode(),
        body,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


@router.post("/elevenlabs")
async def elevenlabs_webhook(
    request: Request,
    x_elevenlabs_signature: str = Header(default=""),
):
    body = await request.body()

    if not verify_signature(body, x_elevenlabs_signature):
        logger.warning("Invalid webhook signature")
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    try:
        payload = await request.json()
        result  = await handle_elevenlabs_webhook(payload)
        return {"status": "received", "id": result.get("inserted_id")}
    except Exception as e:
        logger.error(f"Webhook error: {e}", exc_info=True)
        # Always return 200 so ElevenLabs does not retry indefinitely
        return {"status": "error", "detail": str(e)}
