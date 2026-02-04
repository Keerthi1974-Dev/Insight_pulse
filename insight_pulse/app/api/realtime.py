from fastapi import APIRouter, Depends
from sqlalchemy import text

from insight_pulse.app.core.database import engine
from insight_pulse.app.dependencies.auth import validate_api_key

router = APIRouter(prefix="/realtime", tags=["Real-Time Metrics"])


# -------------------------------
# 1️⃣ Recent Events API
# -------------------------------
@router.get("/recent-events")
async def recent_events(
    limit: int = 20,
    project_id=Depends(validate_api_key)
):
    async with engine.connect() as conn:
        result = await conn.execute(
            text("""
                SELECT event_name, session_id, user_id, occurred_at
                FROM events
                WHERE project_id = :project_id
                ORDER BY occurred_at DESC
                LIMIT :limit
            """),
            {"project_id": project_id, "limit": limit}
        )

        events = [
            {
                "event_name": row.event_name,
                "session_id": str(row.session_id),
                "user_id": str(row.user_id) if row.user_id else None,
                "occurred_at": row.occurred_at
            }
            for row in result.fetchall()
        ]

    return {"recent_events": events}


#------------------------------------
#Event rate API
#-------------------------------------

@router.get("/event-rate")
async def event_rate(
    minutes: int = 5,
    project_id=Depends(validate_api_key)
):
    async with engine.connect() as conn:
        result = await conn.execute(
            text("""
                SELECT COUNT(*) AS event_count
                FROM events
                WHERE project_id = :project_id
                  AND occurred_at >= NOW() - (:minutes * INTERVAL '1 minute')
            """),
            {"project_id": project_id, "minutes": minutes}
        )

        row = result.fetchone()

    return {
        "minutes": minutes,
        "event_count": row.event_count if row else 0
    }



# -------------------------------
# 3️⃣ Active Users API
# -------------------------------
@router.get("/active-users")
async def active_users(
    minutes: int = 5,
    project_id=Depends(validate_api_key)
):
    async with engine.connect() as conn:
        result = await conn.execute(
            text("""
                SELECT COUNT(DISTINCT user_id) AS active_users
                FROM events
                WHERE project_id = :project_id
                  AND occurred_at >= NOW() - (:minutes * INTERVAL '1 minute')
            """),
            {"project_id": project_id, "minutes": minutes}
        )

        row = result.fetchone()

    return {
        "minutes": minutes,
        "active_users": row.active_users if row else 0
    }
