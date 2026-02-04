import asyncio
from insight_pulse.app.core.queue import event_queue
from insight_pulse.app.core.database import engine
from sqlalchemy import text

async def event_aggregator_worker():
    while True:
        event = await event_queue.get()

        try:
            async with engine.begin() as conn:
                await conn.execute(
                    text("""
                        INSERT INTO event_aggregates (project_id, event_name, count)
                        VALUES (:project_id, :event_name, 1)
                        ON CONFLICT (project_id, event_name)
                        DO UPDATE SET count = event_aggregates.count + 1
                    """),
                    event
                )
        except Exception:
            # retry logic: put back in queue
            await event_queue.put(event)

        event_queue.task_done()
