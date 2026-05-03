import uuid
import datetime

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.models.models import WorkItem, RCA

router = APIRouter(
    prefix='/api/incidents',
    tags=['RCA']
)

RCA_CATEGORIES = [
    'Infrastructure Failure',
    'Configuration Error',
    'Dependency Failure',
    'Code Defect',
    'Capacity Issue',
    'Security Incident',
    'Human Error',
    'Unknown'
]


class RCACreate(BaseModel):

    start_time: datetime.datetime
    end_time: datetime.datetime

    root_cause_category: str
    root_cause: str
    fix_applied: str
    prevention_steps: str


@router.post('/{incident_id}/rca')
async def submit_rca(
    incident_id: str,
    payload: RCACreate,
    request: Request
):

    pg_factory = request.app.state.pg_factory

    if payload.root_cause_category not in RCA_CATEGORIES:

        raise HTTPException(
            400,
            'Invalid category'
        )

    if payload.end_time <= payload.start_time:

        raise HTTPException(
            400,
            'end_time must be after start_time'
        )

    mttr = (
        payload.end_time - payload.start_time
    ).total_seconds() / 60

    async with pg_factory() as s:

        async with s.begin():

            wi = await s.get(
                WorkItem,
                uuid.UUID(incident_id)
            )

            if not wi:
                raise HTTPException(404, 'Not found')

            rca = RCA(
                work_item_id=wi.id,
                **payload.model_dump(),
                mttr_minutes=round(mttr, 2)
            )

            s.add(rca)

    return {
        'mttr_minutes': round(mttr, 2),
        'message': (
            'RCA submitted. '
            'You can now close the incident.'
        )
    }
