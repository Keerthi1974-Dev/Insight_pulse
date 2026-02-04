from fastapi import Header, HTTPException, status
from sqlalchemy import text
from insight_pulse.app.core.database import engine
from insight_pulse.app.core.security import hash_api_key

async def verify_api_key(x_api_key: str = Header(...)):
    hashed_key = hash_api_key(x_api_key)

    query = text("""
        SELECT project_id
        FROM api_keys
        WHERE key_hash = :key_hash
          AND is_active = true
    """)

    async with engine.connect() as conn:
        result = await conn.execute(query, {"key_hash": hashed_key})
        row = result.fetchone()

    if not row:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or inactive API key"
        )

    return row.project_id
