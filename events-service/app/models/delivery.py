from sqlalchemy import String, DateTime, JSON, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional
from app.database import Base

class Delivery(Base):
    """ORM-модель доставки для PostgreSQL."""
    __tablename__ = "deliveries"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        index=True
    )
    event_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("events.id"),
        nullable=False,
        index=True
    )
    channel: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True  # "websocket" или "email"
    )
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="queued"  # "queued", "sent", "failed"
    )
    meta: Mapped[Optional[dict]] = mapped_column(
        JSON,
        nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )