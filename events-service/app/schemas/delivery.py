from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class DeliveryOut(BaseModel):
    id: int
    event_id: int
    channel: str
    status: str
    meta: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True

class DeliveryResponse(BaseModel):
    event_id: int
    delivery_ids: list[int]