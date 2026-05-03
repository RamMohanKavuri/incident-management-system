from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from motor.motor_asyncio import AsyncIOMotorClient
from redis.asyncio import Redis
from app.config import settings

engine = create_async_engine(settings.POSTGRES_URL)
pg_factory = async_sessionmaker(engine, expire_on_commit=False)

mongo_client = AsyncIOMotorClient(settings.MONGO_URL)
mongo_db = mongo_client[settings.MONGO_DB]

redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)