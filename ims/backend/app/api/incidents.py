import uuid, json
from fastapi import APIRouter, HTTPException
from sqlalchemy import select, update
from app.models.models import WorkItem
from app.workflow.state_machine import WorkItemStateMachine

router = APIRouter(prefix='/api/incidents', tags=['Incidents'])

@router.get('/')
async def list_incidents(pg_factory, redis_client):
    cached = await redis_client.hgetall('dashboard:active')
    if cached:
        return [json.loads(v) for v in cached.values()]

    async with pg_factory() as s:
        result = await s.execute(
            select(WorkItem)
            .where(WorkItem.status != 'CLOSED')
            .order_by(WorkItem.severity, WorkItem.created_at.desc())
        )
        return [_to_dict(wi) for wi in result.scalars().all()]

@router.get('/{incident_id}')
async def get_incident(incident_id: str, pg_factory, mongo_db):
    async with pg_factory() as s:
        wi = await s.get(WorkItem, uuid.UUID(incident_id))
        if not wi:
            raise HTTPException(404, 'Not found')

    signals = await mongo_db.signals.find(
        {'work_item_id': incident_id}, {'_id': 0}
    ).sort('timestamp', -1).limit(100).to_list(100)

    return {**_to_dict(wi), 'signals': signals}

@router.patch('/{incident_id}/transition')
async def transition(incident_id: str, pg_factory, redis_client):
    async with pg_factory() as s:
        async with s.begin():
            wi = await s.get(WorkItem, uuid.UUID(incident_id))
            if not wi:
                raise HTTPException(404, 'Not found')

            rca_data = None
            if wi.rca:
                rca_data = {
                    'root_cause': wi.rca.root_cause,
                    'fix_applied': wi.rca.fix_applied,
                    'prevention_steps': wi.rca.prevention_steps,
                    'root_cause_category': wi.rca.root_cause_category
                }

            try:
                new_status = WorkItemStateMachine.transition(wi.status, rca_data)
            except ValueError as e:
                raise HTTPException(400, str(e))

            wi.status = new_status

    if new_status == 'CLOSED':
        await redis_client.hdel('dashboard:active', incident_id)

    return {'incident_id': incident_id, 'new_status': new_status}


def _to_dict(wi):
    return {
        'id': str(wi.id),
        'component_id': wi.component_id,
        'component_type': wi.component_type,
        'status': wi.status,
        'severity': wi.severity,
        'signal_count': wi.signal_count,
        'created_at': wi.created_at.isoformat() if wi.created_at else None
    }
