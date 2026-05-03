import asyncio
import json
from app.ingestion.buffer import signal_buffer
from app.processing.debouncer import debouncer
from app.workflow.alert_strategy import AlertContext, SEVERITY_MAP
from app.models.postgres import WorkItem
from sqlalchemy import update, select
from sqlalchemy.exc import IntegrityError
import uuid

_signal_count = 0
_create_lock = asyncio.Lock()

async def process_signals(pg_factory, mongo_db, redis_client):
    global _signal_count
    while True:
        signal = await signal_buffer.get()
        try:
            _signal_count += 1
            async with _create_lock:
                should_create, existing_id = await debouncer.process(signal)
                if should_create:
                    try:
                        wi = await _create_work_item(pg_factory, signal)
                        wid = str(wi.id)
                        await debouncer.register_work_item(signal["component_id"], wid)
                        await mongo_db.signals.insert_one({**signal, "work_item_id": wid})
                        AlertContext.alert(signal["component_type"],
                            {"id": wid, "component_id": signal["component_id"]})
                        await redis_client.hset("dashboard:active", wid,
                            json.dumps({
                                "id": wid, "status": "OPEN",
                                "component_id": signal["component_id"],
                                "component_type": signal["component_type"],
                                "severity": SEVERITY_MAP.get(signal["component_type"], "P2"),
                                "signal_count": 1,
                                "created_at": signal["timestamp"]
                            }))
                    except IntegrityError:
                        existing = await _find_existing(pg_factory, signal["component_id"])
                        if existing:
                            eid = str(existing.id)
                            await debouncer.register_work_item(signal["component_id"], eid)
                            await mongo_db.signals.insert_one({**signal, "work_item_id": eid})
                            await _increment_count(pg_factory, redis_client, eid)
                else:
                    await mongo_db.signals.insert_one({**signal, "work_item_id": existing_id})
                    if existing_id:
                        await _increment_count(pg_factory, redis_client, existing_id)
        except Exception as e:
            print(f"[Worker Error] {e}")
        finally:
            signal_buffer.task_done()


async def metrics_printer():
    global _signal_count
    prev = 0
    while True:
        await asyncio.sleep(5)
        rate = (_signal_count - prev) / 5
        prev = _signal_count
        print(f"[METRICS] {rate:.1f} signals/sec | buffer={signal_buffer.qsize()}")


async def _create_work_item(pg_factory, signal, retries=3):
    for attempt in range(retries):
        try:
            async with pg_factory() as s:
                async with s.begin():
                    wi = WorkItem(
                        component_id=signal["component_id"],
                        component_type=signal["component_type"],
                        status="OPEN",
                        severity=SEVERITY_MAP.get(signal["component_type"], "P2"),
                        signal_count=1)
                    s.add(wi)
                    await s.flush()
                    await s.refresh(wi)
                    return wi
        except IntegrityError:
            raise
        except Exception as e:
            if attempt == retries - 1:
                raise
            print(f"[Retry {attempt+1}/3] DB write failed: {e}")
            await asyncio.sleep(0.5 * (attempt + 1))


async def _find_existing(pg_factory, component_id: str):
    async with pg_factory() as s:
        result = await s.execute(
            select(WorkItem)
            .where(WorkItem.component_id == component_id)
            .where(WorkItem.status == "OPEN")
        )
        return result.scalars().first()


async def _increment_count(pg_factory, redis_client, work_item_id: str, retries=3):
    for attempt in range(retries):
        try:
            # Update PostgreSQL
            async with pg_factory() as s:
                async with s.begin():
                    await s.execute(
                        update(WorkItem)
                        .where(WorkItem.id == uuid.UUID(work_item_id))
                        .values(signal_count=WorkItem.signal_count + 1))
            break
        except Exception as e:
            if attempt == retries - 1:
                raise
            print(f"[Retry {attempt+1}/3] Increment failed: {e}")
            await asyncio.sleep(0.5 * (attempt + 1))

    # Update Redis cache so dashboard shows correct signal count
    cached = await redis_client.hget("dashboard:active", work_item_id)
    if cached:
        data = json.loads(cached)
        data["signal_count"] = data.get("signal_count", 1) + 1
        await redis_client.hset("dashboard:active", work_item_id, json.dumps(data))