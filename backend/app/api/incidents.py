import uuid
import json
from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from app.models.postgres import WorkItem
from app.workflow.state_machine import WorkItemStateMachine
from app.database import pg_factory, mongo_db, redis_client

router = APIRouter(prefix="/api/incidents", tags=["Incidents"])

@router.get("/")
async def list_incidents():
    cached = await redis_client.hgetall("dashboard:active")
    if cached:
        return [json.loads(v) for v in cached.values()]
    async with pg_factory() as s:
        result = await s.execute(
            select(WorkItem)
            .where(WorkItem.status != "CLOSED")
            .order_by(WorkItem.severity, WorkItem.created_at.desc())
        )
        items = result.scalars().all()
        return [_to_dict(wi) for wi in items]

@router.get("/{incident_id}")
async def get_incident(incident_id: str):
    async with pg_factory() as s:
        wi = await s.get(WorkItem, uuid.UUID(incident_id))
        if not wi:
            raise HTTPException(404, "Not found")
    signals = await mongo_db.signals.find(
        {"work_item_id": incident_id}, {"_id": 0}
    ).sort("timestamp", -1).limit(100).to_list(100)
    return {**_to_dict(wi), "signals": signals}

@router.patch("/{incident_id}/transition")
async def transition_incident(incident_id: str):
    from sqlalchemy.orm import selectinload
    async with pg_factory() as s:
        async with s.begin():
            result = await s.execute(
                select(WorkItem)
                .options(selectinload(WorkItem.rca))
                .where(WorkItem.id == uuid.UUID(incident_id))
            )
            wi = result.scalars().first()
            if not wi:
                raise HTTPException(404, "Not found")
            rca_data = None
            if wi.rca:
                rca_data = {
                    "root_cause": wi.rca.root_cause,
                    "fix_applied": wi.rca.fix_applied,
                    "prevention_steps": wi.rca.prevention_steps,
                    "root_cause_category": wi.rca.root_cause_category
                }
            try:
                new_status = WorkItemStateMachine.transition(wi.status, rca_data)
            except ValueError as e:
                raise HTTPException(400, str(e))
            wi.status = new_status
            new_status_val = new_status
    if new_status_val == "CLOSED":
        await redis_client.hdel("dashboard:active", incident_id)
    else:
        await redis_client.hset("dashboard:active", incident_id,
            json.dumps({
                "id": incident_id,
                "status": new_status_val,
                "component_id": wi.component_id,
                "component_type": wi.component_type,
                "severity": wi.severity,
                "signal_count": wi.signal_count,
                "created_at": wi.created_at.isoformat() if wi.created_at else None
            }))
    return {"incident_id": incident_id, "new_status": new_status_val}

def _to_dict(wi):
    return {
        "id": str(wi.id),
        "component_id": wi.component_id,
        "component_type": wi.component_type,
        "status": wi.status,
        "severity": wi.severity,
        "signal_count": wi.signal_count,
        "created_at": wi.created_at.isoformat() if wi.created_at else None,
    }