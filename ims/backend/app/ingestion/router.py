import uuid
import datetime

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from app.ingestion.buffer import (
    signal_buffer,
    BufferFullError
)

from app.ingestion.rate_limiter import (
    rate_limiter
)


router = APIRouter(
    prefix='/ingest',
    tags=['Ingestion']
)


class SignalPayload(BaseModel):
    component_id: str
    component_type: str   # RDBMS | CACHE | API | MCP | QUEUE | NOSQL
    error_code: str

    error_message: Optional[str] = None
    latency_ms: Optional[float] = None
    metadata: Optional[dict] = {}


@router.post('/signal')
async def ingest_signal(payload: SignalPayload):

    # 1. Rate limit
    if not await rate_limiter.acquire():
        raise HTTPException(
            status_code=429,
            detail='Rate limit exceeded'
        )

    # 2. Enrich signal
    signal = payload.model_dump()

    signal['signal_id'] = str(uuid.uuid4())

    signal['timestamp'] = (
        datetime.datetime.utcnow().isoformat()
    )

    signal['work_item_id'] = None

    # 3. Push to buffer (non-blocking)
    try:
        await signal_buffer.put(signal)

    except BufferFullError:
        raise HTTPException(
            status_code=503,
            detail='System overloaded. Try again.'
        )

    return {
        'status': 'accepted',
        'signal_id': signal['signal_id']
    }
