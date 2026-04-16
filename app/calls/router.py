import csv
import io
import asyncio
import httpx
from fastapi import APIRouter, Depends, Query, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.auth.dependencies import get_current_user
from app.calls.service import list_calls, get_call_by_id, sync_conversations
from app.calls.models import CallListResponse, CallDetail
from app.elevenlabs.client import initiate_outbound_call
from app.config import settings

router = APIRouter()


class InitiateCallRequest(BaseModel):
    phone_number: str
    client_id: str = "fedfina"


@router.post("/initiate")
async def initiate_call(
    body: InitiateCallRequest,
    _: dict = Depends(get_current_user),
):
    """Trigger an outbound call to the given phone number via ElevenLabs + Twilio."""
    try:
        agent_id = settings.elevenlabs_agent_id_fedfina
        result = await initiate_outbound_call(
            phone_number=body.phone_number,
            agent_id=agent_id,
        )
        return {"status": "initiated", "data": result}
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Call initiation failed: {str(e)}")


async def process_batch_calls(phone_numbers: list[str], agent_id: str):
    """Process a batch of calls sequentially."""
    for phone in phone_numbers:
        try:
            await initiate_outbound_call(phone_number=phone, agent_id=agent_id)
            await asyncio.sleep(2) # Prevent rapid API limits
        except Exception as e:
            print(f"Batch call failed for {phone}: {e}")


@router.post("/batch")
async def initiate_batch_calls(
    background_tasks: BackgroundTasks,
    client_id: str = Form("fedfina"),
    file: UploadFile = File(...),
    _: dict = Depends(get_current_user),
):
    """Trigger a batch of outbound calls via CSV."""
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed.")
    
    contents = await file.read()
    try:
        decoded = contents.decode("utf-8")
        reader = csv.reader(io.StringIO(decoded))
        phone_numbers = []
        for row in reader:
            if row and row[0].strip():
                phone_numbers.append(row[0].strip())
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid CSV format.")
        
    if not phone_numbers:
        raise HTTPException(status_code=400, detail="CSV file is empty or missing phone numbers.")

    agent_id = settings.elevenlabs_agent_id_fedfina
    
    # Process calls in the background so request can complete quickly and user isn't stuck waiting
    background_tasks.add_task(process_batch_calls, phone_numbers, agent_id)
    
    return {
        "status": "processing",
        "message": f"Successfully queued {len(phone_numbers)} outbound calls in the background."
    }


@router.get("", response_model=CallListResponse)
async def get_calls(
    page: int          = Query(1, ge=1),
    limit: int         = Query(20, ge=1, le=100),
    outcome: str       = Query(None),
    category: str      = Query(None),
    customer_name: str = Query(None),
    client_id: str     = Query(None),
    date_from: str     = Query(None),
    date_to: str       = Query(None),
    search: str        = Query(None),
    _: dict            = Depends(get_current_user),
):
    return await list_calls(
        page=page, limit=limit, outcome=outcome,
        category=category, customer_name=customer_name,
        client_id=client_id,
        date_from=date_from, date_to=date_to,
        search=search,
    )


@router.get("/{call_id}", response_model=CallDetail)
async def get_call(call_id: str, _: dict = Depends(get_current_user)):
    call = await get_call_by_id(call_id)
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    return call


@router.get("/{call_id}/audio")
async def get_call_audio(call_id: str):
    """
    Proxy the audio stream from ElevenLabs to bypass the frontend needing an API key.
    We fetch the call from our DB to find the conversation_id.
    """
    call = await get_call_by_id(call_id)
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
        
    conversation_id = call.get("conversation_id")
    if not conversation_id:
        raise HTTPException(status_code=404, detail="No conversation ID linked to this call")
        
    url = f"{settings.elevenlabs_api_base}/v1/convai/conversations/{conversation_id}/audio"
    headers = {"xi-api-key": settings.elevenlabs_api_key}

    async def stream():
        async with httpx.AsyncClient(timeout=60.0) as client:
            async with client.stream("GET", url, headers=headers) as response:
                if response.status_code != 200:
                    yield b""
                    return
                async for chunk in response.aiter_bytes():
                    yield chunk

    return StreamingResponse(stream(), media_type="audio/mpeg")


@router.post("/sync")
async def sync(
    client_id: str = Query(None),
    _: dict = Depends(get_current_user),
):
    """Manually pull latest conversations from ElevenLabs API."""
    return await sync_conversations(client_id=client_id)
