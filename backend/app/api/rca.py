import uuid
import datetime
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.models.postgres import WorkItem, RCA
from app.database import pg_factory

router = APIRouter(prefix="/api/incidents", tags=["RCA"])

class RCACreate(BaseModel):
    start_time: datetime.datetime
    end_time: datetime.datetime
    root_cause_category: str
    root_cause: str
    fix_applied: str
    prevention_steps: str

@router.post("/{incident_id}/rca")
async def submit_rca(incident_id: str, payload: RCACreate):
    if payload.end_time <= payload.start_time:
        raise HTTPException(400, "end_time must be after start_time")
    mttr = (payload.end_time - payload.start_time).total_seconds() / 60
    async with pg_factory() as s:
        async with s.begin():
            wi = await s.get(WorkItem, uuid.UUID(incident_id))
            if not wi:
                raise HTTPException(404, "Not found")
            rca = RCA(
                work_item_id=wi.id,
                start_time=payload.start_time,
                end_time=payload.end_time,
                root_cause_category=payload.root_cause_category,
                root_cause=payload.root_cause,
                fix_applied=payload.fix_applied,
                prevention_steps=payload.prevention_steps,
                mttr_minutes=round(mttr, 2)
            )
            s.add(rca)
    return {"mttr_minutes": round(mttr, 2), "message": "RCA submitted successfully."}