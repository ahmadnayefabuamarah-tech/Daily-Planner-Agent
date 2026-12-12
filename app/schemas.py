from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, examples=["مراجعة محاضرة الذكاء الاصطناعي"])
    description: Optional[str] = Field(None, examples=["تلخيص شابتر 4 وحل التمارين"])
    priority: str = Field(default="medium", pattern="^(low|medium|high)$")
    due_date: Optional[str] = Field(None, examples=["2026-12-10"])

class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = Field(None, pattern="^(low|medium|high)$")
    is_completed: Optional[bool] = None
    due_date: Optional[str] = None

class TaskResponse(TaskBase):
    id: int
    is_completed: bool
    created_at: datetime

    model_config = {"from_attributes": True}