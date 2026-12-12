from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime, timezone
from .database import Base

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    description = Column(String, nullable=True)
    priority = Column(String, default="medium")  # low, medium, high
    is_completed = Column(Boolean, default=False)
    due_date = Column(String, nullable=True)     # بصيغة YYYY-MM-DD
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))