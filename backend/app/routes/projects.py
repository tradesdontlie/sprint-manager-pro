from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.models import ProjectModel, TaskModel, SprintModel, TaskStatus, SprintStatus
from app.schemas.project import Project, ProjectCreate, ProjectUpdate, ProjectStats

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=List[Project])
def list_projects(db: Session = Depends(get_db)):
    """List all projects"""
    projects = db.query(ProjectModel).all()
    return projects


@router.post("", response_model=Project, status_code=status.HTTP_201_CREATED)
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new project"""
    db_project = ProjectModel(**project.model_dump())
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project


@router.get("/{project_id}", response_model=Project)
def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get project by ID"""
    project = db.query(ProjectModel).filter(ProjectModel.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.patch("/{project_id}", response_model=Project)
def update_project(project_id: int, project_update: ProjectUpdate, db: Session = Depends(get_db)):
    """Update project"""
    project = db.query(ProjectModel).filter(ProjectModel.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    update_data = project_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)

    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: int, db: Session = Depends(get_db)):
    """Delete project"""
    project = db.query(ProjectModel).filter(ProjectModel.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    db.delete(project)
    db.commit()
    return None


@router.get("/{project_id}/stats", response_model=ProjectStats)
def get_project_stats(project_id: int, db: Session = Depends(get_db)):
    """Get project statistics"""
    project = db.query(ProjectModel).filter(ProjectModel.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Get task statistics
    total_tasks = db.query(TaskModel).filter(TaskModel.project_id == project_id).count()
    completed_tasks = db.query(TaskModel).filter(
        TaskModel.project_id == project_id,
        TaskModel.status == TaskStatus.done
    ).count()
    in_progress_tasks = db.query(TaskModel).filter(
        TaskModel.project_id == project_id,
        TaskModel.status == TaskStatus.in_progress
    ).count()

    # Get sprint statistics
    total_sprints = db.query(SprintModel).filter(SprintModel.project_id == project_id).count()
    active_sprints = db.query(SprintModel).filter(
        SprintModel.project_id == project_id,
        SprintModel.status == SprintStatus.active
    ).count()

    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

    return ProjectStats(
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        in_progress_tasks=in_progress_tasks,
        total_sprints=total_sprints,
        active_sprints=active_sprints,
        completion_rate=round(completion_rate, 2)
    )
