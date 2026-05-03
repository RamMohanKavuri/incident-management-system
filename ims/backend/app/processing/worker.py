import asyncio
import uuid
import json

from sqlalchemy import update

from app.ingestion.buffer import signal_buffer
from app.processing.debouncer import debouncer
from app.workflow.alert_strategy import (
    AlertContext,
    SEVERITY_MAP
)

from app.models.models import WorkItem


_signal_count = 0


async def process_signals(
    pg_session_factory,
    mongo_db,
    redis_client
):
    global _signal_count

    while True:

        signal = await signal_buffer.get()

        try:
            _signal_count += 1

            should_create, existing_id = (
                await debouncer.process(signal)
            )

            # Always store raw signal in MongoDB
            await mongo_db.signals.insert_one({
                **signal
            })

            # Create new WorkItem
            if should_create:

                wi = await _create_work_item(
                    pg_session_factory,
                    signal
                )

                wid = str(wi.id)

                await debouncer.register_work_item(
                    signal['component_id'],
                    wid
                )

                await mongo_db.signals.update_one(
                    {'signal_id': signal['signal_id']},
                    {'$set': {'work_item_id': wid}}
                )

                AlertContext.alert(
                    signal['component_type'],
                    {
                        'id': wid,
                        'component_id': signal['component_id']
                    }
                )

                await redis_client.hset(
                    'dashboard:active',
                    wid,
                    json.dumps({
                        'id': wid,
                        'status': 'OPEN',
                        'component_id': signal['component_id'],
                        'severity': SEVERITY_MAP.get(
                            signal['component_type'],
                            'P2'
                        )
                    })
                )

            # Existing WorkItem
            elif existing_id:

                await mongo_db.signals.update_one(
                    {'signal_id': signal['signal_id']},
                    {'$set': {'work_item_id': existing_id}}
                )

                await _increment_count(
                    pg_session_factory,
                    existing_id
                )

        except Exception as e:
            print(f'[Worker Error] {e}')

        finally:
            signal_buffer.task_done()


async def metrics_printer():
    global _signal_count

    prev = 0

    while True:
        await asyncio.sleep(5)

        rate = (_signal_count - prev) / 5
        prev = _signal_count

        print(
            f'[METRICS] '
            f'{rate:.1f} signals/sec | '
            f'buffer={signal_buffer.qsize()}'
        )


async def _create_work_item(
    pg_factory,
    signal
):
    async with pg_factory() as s:

        async with s.begin():

            wi = WorkItem(
                component_id=signal['component_id'],
                component_type=signal['component_type'],
                status='OPEN',
                severity=SEVERITY_MAP.get(
                    signal['component_type'],
                    'P2'
                ),
                signal_count=1
            )

            s.add(wi)

            await s.flush()
            await s.refresh(wi)

            return wi


async def _increment_count(
    pg_factory,
    work_item_id: str
):
    async with pg_factory() as s:

        async with s.begin():

            await s.execute(
                update(WorkItem)
                .where(
                    WorkItem.id == uuid.UUID(work_item_id)
                )
                .values(
                    signal_count=WorkItem.signal_count + 1
                )
            )
