from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from insight_pulse.app.core.database import engine
from insight_pulse.app.dependencies.auth import validate_api_key
from insight_pulse.app.schemas.events import Event, EventBatch
from insight_pulse.app.core.queue import event_queue
from insight_pulse.app.core.rate_limiter import rate_limit
from typing import Union
from uuid import UUID
import uuid
import json

router = APIRouter(prefix="/events", tags=["Events"])


def normalize_event(event):
    if not event.event_name or not event.event_name.strip():
        raise HTTPException(status_code=400, detail="event_name is required")

    if event.event_data and not isinstance(event.event_data, dict):
        raise HTTPException(status_code=400, detail="event_data must be an object")

    return {
        "event_name": event.event_name.strip().lower(),
        "session_id": event.session_id,
        "event_data": event.event_data or {}
    }


@router.post("/identify")
async def identify_user(
    session_id: UUID,
    user_id: UUID,
    project_id=Depends(validate_api_key)
):
    # ✅ Rate limiting per project
    rate_limit(str(project_id))

    async with engine.begin() as conn:
        await conn.execute(
            text("""
                UPDATE events
                SET user_id = :user_id
                WHERE session_id = :session_id
                  AND project_id = :project_id
            """),
            {
                "session_id": session_id,
                "user_id": user_id,
                "project_id": project_id
            }
        )

    return {"status": "identity merged"}


@router.post("/track")
async def track_events(
    payload: Union[Event, EventBatch],
    project_id=Depends(validate_api_key)
):
    # ✅ Rate limit ingestion
    rate_limit(str(project_id))

    queue_items = []

    async with engine.begin() as conn:

        if isinstance(payload, EventBatch):
            for event in payload.events:
                normalized = normalize_event(event)

                await conn.execute(
                    text("""
                        INSERT INTO events (
                            id, project_id, session_id, event_name, event_data, occurred_at
                        )
                        VALUES (
                            :id, :project_id, :session_id, :event_name, :event_data, CURRENT_TIMESTAMP
                        )
                    """),
                    {
                        "id": str(uuid.uuid4()),
                        "project_id": project_id,
                        "session_id": normalized["session_id"],
                        "event_name": normalized["event_name"],
                        "event_data": json.dumps(normalized["event_data"]),
                    }
                )

                queue_items.append(normalized["event_name"])

        else:
            normalized = normalize_event(payload)

            await conn.execute(
                text("""
                    INSERT INTO events (
                        id, project_id, session_id, event_name, event_data, occurred_at
                    )
                    VALUES (
                        :id, :project_id, :session_id, :event_name, :event_data, CURRENT_TIMESTAMP
                    )
                """),
                {
                    "id": str(uuid.uuid4()),
                    "project_id": project_id,
                    "session_id": normalized["session_id"],
                    "event_name": normalized["event_name"],
                    "event_data": json.dumps(normalized["event_data"]),
                }
            )

            queue_items.append(normalized["event_name"])

    # ✅ Push to queue AFTER DB commit
    for event_name in queue_items:
        await event_queue.put({
            "project_id": project_id,
            "event_name": event_name
        })

    return {"status": "accepted"}
