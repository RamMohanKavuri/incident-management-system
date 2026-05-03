import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from motor.motor_asyncio import AsyncIOMotorClient
from redis.asyncio import Redis

from app.core.config import settings
from app.models.models import Base

from app.ingestion.router import router as ingest_router
from app.api.incidents import router as incidents_router
from app.api.rca import router as rca_router
from app.api.health import router as health_router

from app.processing.worker import process_signals, metrics_printer


# PostgreSQL
engine = create_async_engine(settings.POSTGRES_URL)

pg_factory = async_sessionmaker(
    engine,
    expire_on_commit=False
)

# MongoDB
mongo_client = AsyncIOMotorClient(settings.MONGO_URL)
mongo_db = mongo_client[settings.MONGO_DB]

# Redis
redis_client = Redis.from_url(
    settings.REDIS_URL,
    decode_responses=True
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Mongo indexes
    await mongo_db.signals.create_index('component_id')
    await mongo_db.signals.create_index('work_item_id')

    # ✅ IMPORTANT FIX: attach to app state
    app.state.pg_factory = pg_factory
    app.state.mongo_db = mongo_db
    app.state.redis_client = redis_client

    # Background workers
    workers = [
        asyncio.create_task(
            process_signals(pg_factory, mongo_db, redis_client)
        )
        for _ in range(4)
    ]

    # Metrics task
    metrics = asyncio.create_task(metrics_printer())

    yield

    # Cleanup
    for w in workers:
        w.cancel()

    metrics.cancel()


app = FastAPI(
    title='IMS',
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:3000'],
    allow_methods=['*'],
    allow_headers=['*']
)

# Routers
app.include_router(ingest_router)
app.include_router(incidents_router)
app.include_router(rca_router)
app.include_router(health_router)
