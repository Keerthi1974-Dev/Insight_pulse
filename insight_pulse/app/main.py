from dotenv import load_dotenv
load_dotenv()

import asyncio
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from insight_pulse.app.api.health import router as health_router
from insight_pulse.app.api.ingest import router as ingest_router
from insight_pulse.app.api.api_keys import router as api_keys_router
from insight_pulse.app.api.events import router as events_router
from insight_pulse.app.api.analytics import router as analytics_router
from insight_pulse.app.api.realtime import router as realtime_router
from insight_pulse.app.workers.event_worker import event_aggregator_worker

# ✅ Create FastAPI app FIRST
app = FastAPI(
    title="InsightPulse",
    version="1.0.0",
    description="Product Usage Analytics & Event Tracking Backend"
)

# ✅ Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Static files
app.mount("/ui", StaticFiles(directory="ui"), name="ui")

# ✅ Routers
app.include_router(health_router)
app.include_router(ingest_router)
app.include_router(api_keys_router)
app.include_router(events_router)
app.include_router(analytics_router)
app.include_router(realtime_router)

# ✅ Root endpoint
@app.get("/")
async def root():
    return {"message": "InsightPulse backend running"}

# ✅ Startup worker
@app.on_event("startup")
async def start_workers():
    asyncio.create_task(event_aggregator_worker())
