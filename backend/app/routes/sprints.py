from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, timedelta
from app.core.database import get_db
from app.models.models import SprintModel, TaskModel, SprintStatus, TaskStatus
from app.schemas.sprint import Sprint, SprintCreate, SprintUpdate, SprintStats

router = APIRouter(prefix="/sprints", tags=["sprints"])


@router.get("", response_model=List[Sprint])
def list_sprints(
    status: Optional[SprintStatus] = None,
    project_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """List sprints with optional filters"""
    query = db.query(SprintModel)

    if status:
        query = query.filter(SprintModel.status == status)
    if project_id:
        query = query.filter(SprintModel.project_id == project_id)

    sprints = query.all()
    return sprints


@router.post("", response_model=Sprint, status_code=status.HTTP_201_CREATED)
def create_sprint(sprint: SprintCreate, db: Session = Depends(get_db)):
    """Create a new sprint"""
    db_sprint = SprintModel(**sprint.model_dump())
    db.add(db_sprint)
    db.commit()
    db.refresh(db_sprint)
    return db_sprint


@router.get("/current", response_model=Sprint)
def get_current_sprint(db: Session = Depends(get_db)):
    """Get the currently active sprint"""
    sprint = db.query(SprintModel).filter(SprintModel.status == SprintStatus.active).first()
    if not sprint:
        raise HTTPException(status_code=404, detail="No active sprint found")
    return sprint


@router.get("/{sprint_id}", response_model=Sprint)
def get_sprint(sprint_id: int, db: Session = Depends(get_db)):
    """Get sprint by ID"""
    sprint = db.query(SprintModel).filter(SprintModel.id == sprint_id).first()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")
    return sprint


@router.patch("/{sprint_id}", response_model=Sprint)
def update_sprint(sprint_id: int, sprint_update: SprintUpdate, db: Session = Depends(get_db)):
    """Update sprint"""
    sprint = db.query(SprintModel).filter(SprintModel.id == sprint_id).first()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")

    update_data = sprint_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(sprint, field, value)

    db.commit()
    db.refresh(sprint)
    return sprint


@router.delete("/{sprint_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sprint(sprint_id: int, db: Session = Depends(get_db)):
    """Delete sprint"""
    sprint = db.query(SprintModel).filter(SprintModel.id == sprint_id).first()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")

    db.delete(sprint)
    db.commit()
    return None


@router.post("/{sprint_id}/start", response_model=Sprint)
def start_sprint(sprint_id: int, db: Session = Depends(get_db)):
    """Start a sprint (change status to active)"""
    sprint = db.query(SprintModel).filter(SprintModel.id == sprint_id).first()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")

    if sprint.status != SprintStatus.planning:
        raise HTTPException(status_code=400, detail="Only planning sprints can be started")

    sprint.status = SprintStatus.active
    db.commit()
    db.refresh(sprint)
    return sprint


@router.post("/{sprint_id}/complete", response_model=Sprint)
def complete_sprint(sprint_id: int, db: Session = Depends(get_db)):
    """Complete a sprint (change status to completed)"""
    sprint = db.query(SprintModel).filter(SprintModel.id == sprint_id).first()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")

    if sprint.status != SprintStatus.active:
        raise HTTPException(status_code=400, detail="Only active sprints can be completed")

    sprint.status = SprintStatus.completed
    db.commit()
    db.refresh(sprint)
    return sprint


@router.get("/{sprint_id}/stats", response_model=SprintStats)
def get_sprint_stats(sprint_id: int, db: Session = Depends(get_db)):
    """Get sprint statistics including burndown and velocity data"""
    sprint = db.query(SprintModel).filter(SprintModel.id == sprint_id).first()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint not found")

    # Get task statistics
    tasks = db.query(TaskModel).filter(TaskModel.sprint_id == sprint_id).all()
    total_tasks = len(tasks)
    completed_tasks = sum(1 for t in tasks if t.status == TaskStatus.done)
    in_progress_tasks = sum(1 for t in tasks if t.status == TaskStatus.in_progress)
    remaining_tasks = total_tasks - completed_tasks

    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    # Calculate days
    today = date.today()
    total_days = (sprint.end_date - sprint.start_date).days
    days_remaining = max((sprint.end_date - today).days, 0)

    # Calculate hours
    estimated_hours = sum(t.estimated_hours or 0 for t in tasks)
    actual_hours = sum(t.actual_hours or 0 for t in tasks)

    # Calculate velocity (completed tasks per day)
    days_elapsed = max((today - sprint.start_date).days, 1)
    velocity = completed_tasks / days_elapsed if days_elapsed > 0 else 0

    return SprintStats(
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        in_progress_tasks=in_progress_tasks,
        remaining_tasks=remaining_tasks,
        completion_rate=round(completion_rate, 2),
        days_remaining=days_remaining,
        total_days=total_days,
        estimated_hours=round(estimated_hours, 2),
        actual_hours=round(actual_hours, 2),
        velocity=round(velocity, 2)
    )
