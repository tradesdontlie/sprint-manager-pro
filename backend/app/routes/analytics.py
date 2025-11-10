from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict
from datetime import date, timedelta
from collections import defaultdict
from app.core.database import get_db
from app.models.models import (
    ProjectModel, SprintModel, TaskModel,
    SprintStatus, TaskStatus
)
from app.schemas.analytics import (
    OverallStats, VelocityData, BurndownPoint, TagStats
)

router = APIRouter(prefix="/stats", tags=["analytics"])


@router.get("", response_model=OverallStats)
def get_overall_stats(db: Session = Depends(get_db)):
    """Get overall system statistics"""
    total_projects = db.query(ProjectModel).count()
    total_sprints = db.query(SprintModel).count()
    total_tasks = db.query(TaskModel).count()

    completed_tasks = db.query(TaskModel).filter(
        TaskModel.status == TaskStatus.done
    ).count()

    in_progress_tasks = db.query(TaskModel).filter(
        TaskModel.status == TaskStatus.in_progress
    ).count()

    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    return OverallStats(
        total_projects=total_projects,
        total_sprints=total_sprints,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        in_progress_tasks=in_progress_tasks,
        completion_rate=round(completion_rate, 2)
    )


@router.get("/velocity", response_model=List[VelocityData])
def get_velocity_stats(db: Session = Depends(get_db)):
    """Get velocity data for completed sprints"""
    # Get completed sprints
    sprints = db.query(SprintModel).filter(
        SprintModel.status == SprintStatus.completed
    ).all()

    velocity_data = []

    for sprint in sprints:
        # Count completed tasks in this sprint
        completed_tasks = db.query(TaskModel).filter(
            TaskModel.sprint_id == sprint.id,
            TaskModel.status == TaskStatus.done
        ).count()

        # Sum completed hours
        completed_hours_result = db.query(
            func.sum(TaskModel.actual_hours)
        ).filter(
            TaskModel.sprint_id == sprint.id,
            TaskModel.status == TaskStatus.done
        ).scalar()

        completed_hours = float(completed_hours_result or 0)

        velocity_data.append(VelocityData(
            sprint_id=sprint.id,
            sprint_name=sprint.name,
            completed_tasks=completed_tasks,
            completed_hours=round(completed_hours, 2),
            sprint_start=sprint.start_date,
            sprint_end=sprint.end_date
        ))

    return velocity_data


@router.get("/burndown", response_model=List[BurndownPoint])
def get_burndown_chart(db: Session = Depends(get_db)):
    """Get burndown chart data for the active sprint"""
    # Get active sprint
    sprint = db.query(SprintModel).filter(
        SprintModel.status == SprintStatus.active
    ).first()

    if not sprint:
        return []

    # Get all tasks in sprint
    tasks = db.query(TaskModel).filter(TaskModel.sprint_id == sprint.id).all()
    total_tasks = len(tasks)
    total_hours = sum(t.estimated_hours or 0 for t in tasks)

    # Generate burndown data (simplified version)
    burndown_data = []
    current_date = sprint.start_date
    today = date.today()
    end_date = min(today, sprint.end_date)

    # For a real burndown, you'd track historical data
    # This is a simplified version
    days_elapsed = (end_date - sprint.start_date).days + 1
    total_days = (sprint.end_date - sprint.start_date).days + 1

    completed_tasks = sum(1 for t in tasks if t.status == TaskStatus.done)
    completed_hours = sum(t.actual_hours or 0 for t in tasks if t.status == TaskStatus.done)

    # Create a linear burndown (ideal) vs actual
    for day in range(days_elapsed):
        current_date = sprint.start_date + timedelta(days=day)

        # Ideal burndown (linear)
        ideal_remaining_tasks = total_tasks - (total_tasks * day / total_days)
        ideal_remaining_hours = total_hours - (total_hours * day / total_days)

        # Actual progress (simplified - assumes all progress happened uniformly)
        actual_remaining_tasks = total_tasks - completed_tasks
        actual_remaining_hours = total_hours - completed_hours

        burndown_data.append(BurndownPoint(
            date=current_date,
            remaining_tasks=int(actual_remaining_tasks),
            remaining_hours=round(actual_remaining_hours, 2),
            completed_tasks=completed_tasks,
            completed_hours=round(completed_hours, 2)
        ))

    return burndown_data


@router.get("/tags", response_model=List[TagStats])
def get_tag_statistics(db: Session = Depends(get_db)):
    """Get statistics grouped by tags"""
    # Get all tasks
    tasks = db.query(TaskModel).all()

    # Aggregate by tags
    tag_data = defaultdict(lambda: {'count': 0, 'completed': 0, 'in_progress': 0})

    for task in tasks:
        if task.tags:
            for tag in task.tags:
                tag_data[tag]['count'] += 1
                if task.status == TaskStatus.done:
                    tag_data[tag]['completed'] += 1
                elif task.status == TaskStatus.in_progress:
                    tag_data[tag]['in_progress'] += 1

    # Convert to response format
    result = [
        TagStats(
            tag=tag,
            count=data['count'],
            completed=data['completed'],
            in_progress=data['in_progress']
        )
        for tag, data in tag_data.items()
    ]

    # Sort by count descending
    result.sort(key=lambda x: x.count, reverse=True)

    return result
