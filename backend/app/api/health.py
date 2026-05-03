from fastapi import APIRouter
from app.ingestion.buffer import signal_buffer
from app.database import pg_factory, mongo_db, redis_client
from app.processing.worker import _signal_count
from sqlalchemy import text

router = APIRouter(tags=["Health"])

@router.get("/health")
async def health():
    status = {"status": "ok", "buffer_depth": signal_buffer.qsize(), "checks": {}}
    try:
        async with pg_factory() as s:
            await s.execute(text("SELECT 1"))
        status["checks"]["postgres"] = "ok"
    except Exception as e:
        status["checks"]["postgres"] = f"error: {e}"
        status["status"] = "degraded"
    try:
        await mongo_db.command("ping")
        status["checks"]["mongo"] = "ok"
    except Exception as e:
        status["checks"]["mongo"] = f"error: {e}"
        status["status"] = "degraded"
    try:
        await redis_client.ping()
        status["checks"]["redis"] = "ok"
    except Exception as e:
        status["checks"]["redis"] = f"error: {e}"
        status["status"] = "degraded"
    return status


@router.get("/metrics")
async def metrics():
    return {
        "total_signals_processed": _signal_count,
        "buffer_depth": signal_buffer.qsize(),
        "buffer_capacity": 50000,
        "buffer_usage_percent": round(signal_buffer.qsize() / 50000 * 100, 2)
    }