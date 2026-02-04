from fastapi import APIRouter, Depends
from sqlalchemy import text
from datetime import date
from pydantic import BaseModel
from typing import List

from insight_pulse.app.core.database import engine
from insight_pulse.app.dependencies.auth import validate_api_key

router = APIRouter(prefix="/analytics", tags=["Analytics"])


class FunnelRequest(BaseModel):
    steps: List[str]


@router.get("/dau")
async def daily_active_users(
    date: date,
    project_id=Depends(validate_api_key)
):
    async with engine.connect() as conn:
        result = await conn.execute(
            text("""
                SELECT COUNT(DISTINCT COALESCE(user_id, session_id)) AS dau
                FROM events
                WHERE DATE(occurred_at) = :date
                  AND project_id = :project_id
            """),
            {"date": date, "project_id": project_id}
        )
        dau = result.scalar()

    return {"date": date, "daily_active_users": dau}


@router.get("/event-count")
async def event_count(
    event_name: str,
    project_id=Depends(validate_api_key)
):
    async with engine.connect() as conn:
        result = await conn.execute(
            text("""
                SELECT COUNT(*)
                FROM events
                WHERE event_name = :event_name
                  AND project_id = :project_id
            """),
            {"event_name": event_name.lower(), "project_id": project_id}
        )
        count = result.scalar()

    return {"event_name": event_name, "count": count}


@router.post("/funnel")
async def funnel_analysis(
    payload: FunnelRequest,
    project_id=Depends(validate_api_key)
):
    steps = payload.steps

    async with engine.connect() as conn:
        users = None

        for step in steps:
            result = await conn.execute(
                text("""
                    SELECT DISTINCT COALESCE(user_id, session_id) AS uid
                    FROM events
                    WHERE event_name = :event_name
                      AND project_id = :project_id
                """),
                {"event_name": step.lower(), "project_id": project_id}
            )

            step_users = {row.uid for row in result.fetchall()}
            users = step_users if users is None else users & step_users

    return {
        "steps": steps,
        "completed_users": len(users) if users else 0
    }

    # 📈 Line Chart – Events over Time
@router.get("/events-line")
async def events_line_chart(
    minutes: int = 30,
    project_id=Depends(validate_api_key)
):
    async with engine.connect() as conn:
        result = await conn.execute(
            text("""
                SELECT
                    DATE_TRUNC('minute', occurred_at) AS time,
                    COUNT(*) AS count
                FROM events
                WHERE project_id = :project_id
                  AND occurred_at >= NOW() - (:minutes * INTERVAL '1 minute')
                GROUP BY time
                ORDER BY time
            """),
            {"project_id": project_id, "minutes": minutes}
        )

        data = [
            {"time": row.time, "count": row.count}
            for row in result.fetchall()
        ]

    return {
        "chart_type": "line",
        "data": data
    }


# 📊 Bar Chart – Events by Type
@router.get("/events-bar")
async def events_bar_chart(
    project_id=Depends(validate_api_key)
):
    async with engine.connect() as conn:
        result = await conn.execute(
            text("""
                SELECT
                    event_name,
                    COUNT(*) AS count
                FROM events
                WHERE project_id = :project_id
                GROUP BY event_name
                ORDER BY count DESC
            """),
            {"project_id": project_id}
        )

        data = [
            {"event": row.event_name, "count": row.count}
            for row in result.fetchall()
        ]

    return {
        "chart_type": "bar",
        "data": data
    }


# 📉 Event Trend – Up / Down / Stable
@router.get("/event-trends")
async def event_trends(
    project_id=Depends(validate_api_key)
):
    async with engine.connect() as conn:
        current = await conn.execute(
            text("""
                SELECT COUNT(*) FROM events
                WHERE project_id = :project_id
                  AND occurred_at >= NOW() - INTERVAL '10 minutes'
            """),
            {"project_id": project_id}
        )

        previous = await conn.execute(
            text("""
                SELECT COUNT(*) FROM events
                WHERE project_id = :project_id
                  AND occurred_at BETWEEN
                      NOW() - INTERVAL '20 minutes'
                      AND NOW() - INTERVAL '10 minutes'
            """),
            {"project_id": project_id}
        )

        current_count = current.scalar()
        previous_count = previous.scalar()

    trend = "stable"
    if current_count > previous_count:
        trend = "up"
    elif current_count < previous_count:
        trend = "down"

    return {
        "current_window": current_count,
        "previous_window": previous_count,
        "trend": trend
    }
