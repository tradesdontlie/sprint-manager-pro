from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional, List
from app.models.models import TaskStatus, TaskPriority


class TaskBase(BaseModel):
    """Base task schema"""
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None
    project_id: int
    sprint_id: Optional[int] = None
    status: TaskStatus = TaskStatus.backlog
    priority: TaskPriority = TaskPriority.p3
    tags: List[str] = Field(default_factory=list)
    due_date: Optional[date] = None
    estimated_hours: Optional[float] = Field(None, ge=0)
    actual_hours: Optional[float] = Field(None, ge=0)
    parent_task_id: Optional[int] = None


class TaskCreate(TaskBase):
    """Schema for creating a task"""
    pass


class TaskUpdate(BaseModel):
    """Schema for updating a task"""
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = None
    sprint_id: Optional[int] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    tags: Optional[List[str]] = None
    due_date: Optional[date] = None
    estimated_hours: Optional[float] = Field(None, ge=0)
    actual_hours: Optional[float] = Field(None, ge=0)
    parent_task_id: Optional[int] = None


class Task(TaskBase):
    """Schema for task response"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskMove(BaseModel):
    """Schema for moving task to different sprint"""
    sprint_id: Optional[int] = None


class TaskBatchCreate(BaseModel):
    """Schema for batch creating tasks"""
    tasks: List[TaskCreate]
