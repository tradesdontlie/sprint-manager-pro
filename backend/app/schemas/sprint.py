from pydantic import BaseModel, Field, field_validator
from datetime import datetime, date
from typing import Optional
from app.models.models import SprintStatus


class SprintBase(BaseModel):
    """Base sprint schema"""
    name: str = Field(..., min_length=1, max_length=200)
    goal: Optional[str] = None
    project_id: int
    start_date: date
    end_date: date

    @field_validator('end_date')
    @classmethod
    def end_date_after_start_date(cls, v, info):
        if 'start_date' in info.data and v <= info.data['start_date']:
            raise ValueError('end_date must be after start_date')
        return v


class SprintCreate(SprintBase):
    """Schema for creating a sprint"""
    pass


class SprintUpdate(BaseModel):
    """Schema for updating a sprint"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    goal: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[SprintStatus] = None


class Sprint(SprintBase):
    """Schema for sprint response"""
    id: int
    status: SprintStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SprintStats(BaseModel):
    """Schema for sprint statistics"""
    total_tasks: int
    completed_tasks: int
    in_progress_tasks: int
    remaining_tasks: int
    completion_rate: float
    days_remaining: int
    total_days: int
    estimated_hours: float
    actual_hours: float
    velocity: float
