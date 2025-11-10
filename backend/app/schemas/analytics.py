from pydantic import BaseModel
from typing import Dict, List
from datetime import date


class OverallStats(BaseModel):
    """Schema for overall statistics"""
    total_projects: int
    total_sprints: int
    total_tasks: int
    completed_tasks: int
    in_progress_tasks: int
    completion_rate: float


class VelocityData(BaseModel):
    """Schema for velocity data"""
    sprint_id: int
    sprint_name: str
    completed_tasks: int
    completed_hours: float
    sprint_start: date
    sprint_end: date


class BurndownPoint(BaseModel):
    """Schema for burndown chart data point"""
    date: date
    remaining_tasks: int
    remaining_hours: float
    completed_tasks: int
    completed_hours: float


class TagStats(BaseModel):
    """Schema for tag statistics"""
    tag: str
    count: int
    completed: int
    in_progress: int
