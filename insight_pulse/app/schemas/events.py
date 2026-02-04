from typing import Optional, Dict, List
from uuid import UUID
from pydantic import BaseModel, Field

class Event(BaseModel):
    event_name: str = Field(..., example="user_login")
    session_id: Optional[UUID] = None
    user_id: Optional[UUID] = None   # 🔥 NEW (Day 8)
    event_data: Optional[Dict] = None

class EventBatch(BaseModel):
    events: List[Event]
