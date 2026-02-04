from fastapi import APIRouter
from sqlalchemy import text
from insight_pulse.app.core.database import engine

router = APIRouter()

@router.get("/health")
async def health():
    return {"status": "ok"}

@router.get("/health/db")
async def db_health():
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    return {
        "status": "ok",
        "db": "connected"
    }
