from fastapi import APIRouter, Request
from sqlalchemy import text
from app.ingestion.buffer import signal_buffer

router = APIRouter(tags=['Health'])

@router.get('/health')
async def health(request: Request):

    pg_factory = request.app.state.pg_factory
    mongo_db = request.app.state.mongo_db
    redis_client = request.app.state.redis_client

    status = {
        'status': 'ok',
        'buffer_depth': signal_buffer.qsize(),
        'checks': {}
    }

    try:
        async with pg_factory() as s:
            await s.execute(text('SELECT 1'))

        status['checks']['postgres'] = 'ok'

    except Exception as e:
        status['checks']['postgres'] = str(e)
        status['status'] = 'degraded'

    try:
        await mongo_db.command('ping')

        status['checks']['mongo'] = 'ok'

    except Exception as e:
        status['checks']['mongo'] = str(e)
        status['status'] = 'degraded'

    try:
        await redis_client.ping()

        status['checks']['redis'] = 'ok'

    except Exception as e:
        status['checks']['redis'] = str(e)
        status['status'] = 'degraded'

    return status

