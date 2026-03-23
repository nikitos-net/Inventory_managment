from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime

class EventIn(BaseModel):
    type: str = Field(..., min_length=1, max_length=100)
    user_id: int
    payload: Optional[Dict[str, Any]] = None

class EventOut(BaseModel):
    id: int
    type: str
    user_id: int
    payload: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True

class EventResponse(BaseModel):
    event_id: int
    delivery_ids: list[int]