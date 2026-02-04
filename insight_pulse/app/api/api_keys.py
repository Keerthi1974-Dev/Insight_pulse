from fastapi import APIRouter
from sqlalchemy import text
from insight_pulse.app.core.database import engine
from insight_pulse.app.core.security import generate_api_key, hash_api_key

router = APIRouter(prefix="/api-keys", tags=["API Keys"])

@router.post("/create")
async def create_api_key(project_id: str):
    raw_key = generate_api_key()
    key_hash = hash_api_key(raw_key)

    async with engine.begin() as conn:
        await conn.execute(
            text("""
                INSERT INTO api_keys (project_id, key_hash)
                VALUES (:project_id, :key_hash)
            """),
            {"project_id": project_id, "key_hash": key_hash}
        )

    return {
        "api_key": raw_key,
        "note": "Save this key now. It will not be shown again."
    }

@router.post("/rotate")
async def rotate_api_key(old_key: str):
    from insight_pulse.app.core.security import hash_api_key, generate_api_key

    old_hash = hash_api_key(old_key)
    new_key = generate_api_key()
    new_hash = hash_api_key(new_key)

    async with engine.begin() as conn:
        # deactivate old key
        await conn.execute(
            text("""
                UPDATE api_keys
                SET is_active = FALSE,
                    rotated_at = CURRENT_TIMESTAMP
                WHERE key_hash = :old_hash
            """),
            {"old_hash": old_hash}
        )

        # insert new key for same project
        await conn.execute(
            text("""
                INSERT INTO api_keys (project_id, key_hash)
                SELECT project_id, :new_hash
                FROM api_keys
                WHERE key_hash = :old_hash
            """),
            {"old_hash": old_hash, "new_hash": new_hash}
        )

    return {"new_api_key": new_key}

