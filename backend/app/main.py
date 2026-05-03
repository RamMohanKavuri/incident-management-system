import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, mongo_db, redis_client, pg_factory
from app.models.postgres import Base
from app.ingestion.router import router as ingest_router
from app.api.incidents import router as incidents_router
from app.api.rca import router as rca_router
from app.api.health import router as health_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await mongo_db.signals.create_index("component_id")
    await mongo_db.signals.create_index("work_item_id")
    from app.processing.worker import process_signals, metrics_printer
    workers = [
        asyncio.create_task(process_signals(pg_factory, mongo_db, redis_client))
        for _ in range(4)
    ]
    metrics = asyncio.create_task(metrics_printer())
    yield
    for w in workers:
        w.cancel()
    metrics.cancel()
    await engine.dispose()
    mongo_db.client.close()
    await redis_client.aclose()

app = FastAPI(title="Incident Management System", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingest_router)
app.include_router(incidents_router)
app.include_router(rca_router)
app.include_router(health_router)