from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import TaskModel, TaskStatus, TaskPriority
from app.schemas.task import Task, TaskCreate, TaskUpdate, TaskMove, TaskBatchCreate

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=List[Task])
def list_tasks(
    status: Optional[TaskStatus] = None,
    sprint_id: Optional[int] = None,
    project_id: Optional[int] = None,
    priority: Optional[TaskPriority] = None,
    db: Session = Depends(get_db)
):
    """List tasks with optional filters"""
    query = db.query(TaskModel)

    if status:
        query = query.filter(TaskModel.status == status)
    if sprint_id is not None:
        if sprint_id == 0:
            # Filter for tasks without a sprint (backlog)
            query = query.filter(TaskModel.sprint_id.is_(None))
        else:
            query = query.filter(TaskModel.sprint_id == sprint_id)
    if project_id:
        query = query.filter(TaskModel.project_id == project_id)
    if priority:
        query = query.filter(TaskModel.priority == priority)

    tasks = query.all()
    return tasks


@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    """Create a new task"""
    db_task = TaskModel(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@router.get("/{task_id}", response_model=Task)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Get task by ID"""
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=Task)
def update_task(task_id: int, task_update: TaskUpdate, db: Session = Depends(get_db)):
    """Update task"""
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Delete task"""
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()
    return None


@router.post("/{task_id}/complete", response_model=Task)
def complete_task(task_id: int, db: Session = Depends(get_db)):
    """Mark task as complete"""
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = TaskStatus.done
    db.commit()
    db.refresh(task)
    return task


@router.post("/{task_id}/move", response_model=Task)
def move_task(task_id: int, move_data: TaskMove, db: Session = Depends(get_db)):
    """Move task to a different sprint"""
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.sprint_id = move_data.sprint_id
    db.commit()
    db.refresh(task)
    return task


@router.get("/{task_id}/subtasks", response_model=List[Task])
def get_subtasks(task_id: int, db: Session = Depends(get_db)):
    """Get all subtasks of a task"""
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    subtasks = db.query(TaskModel).filter(TaskModel.parent_task_id == task_id).all()
    return subtasks


@router.post("/batch", response_model=List[Task], status_code=status.HTTP_201_CREATED)
def create_tasks_batch(batch: TaskBatchCreate, db: Session = Depends(get_db)):
    """Create multiple tasks at once"""
    created_tasks = []

    for task_data in batch.tasks:
        db_task = TaskModel(**task_data.model_dump())
        db.add(db_task)
        created_tasks.append(db_task)

    db.commit()

    for task in created_tasks:
        db.refresh(task)

    return created_tasks
