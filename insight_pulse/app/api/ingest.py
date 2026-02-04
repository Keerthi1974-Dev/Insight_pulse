from fastapi import APIRouter, Depends
from insight_pulse.app.dependencies.auth import validate_api_key

router = APIRouter(prefix="/ingest", tags=["Ingest"])

@router.post("/")
async def ingest_event(
    event: dict,
    project_id=Depends(validate_api_key)
):
    return {
        "status": "accepted",
        "project_id": project_id,
        "event": event
    }
