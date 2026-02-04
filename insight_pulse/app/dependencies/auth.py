from fastapi import Header, HTTPException
from sqlalchemy import text
from insight_pulse.app.core.database import engine

async def validate_api_key(
    x_api_key: str = Header(..., alias="X-API-Key")
):
    # TEMP: just prove key reaches backend & DB is queried
    async with engine.connect() as conn:
        result = await conn.execute(
            text("""
                SELECT project_id
                FROM api_keys
                WHERE is_active = TRUE
                LIMIT 1
            """)
        )
        row = result.fetchone()

    if not row:
        raise HTTPException(status_code=401, detail="No active API key")

    return row.project_id
