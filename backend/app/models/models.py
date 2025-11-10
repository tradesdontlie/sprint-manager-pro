from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Date, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class ProjectModel(Base):
    """Project database model"""
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    color = Column(String(7), default="#3B82F6")  # Hex color
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    sprints = relationship("SprintModel", back_populates="project", cascade="all, delete-orphan")
    tasks = relationship("TaskModel", back_populates="project", cascade="all, delete-orphan")


class SprintStatus(str, enum.Enum):
    """Sprint status enumeration"""
    planning = "planning"
    active = "active"
    completed = "completed"
    archived = "archived"


class SprintModel(Base):
    """Sprint database model"""
    __tablename__ = "sprints"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    goal = Column(Text, nullable=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(Enum(SprintStatus), default=SprintStatus.planning)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("ProjectModel", back_populates="sprints")
    tasks = relationship("TaskModel", back_populates="sprint")
    images = relationship("ImageModel", back_populates="sprint", cascade="all, delete-orphan")


class TaskStatus(str, enum.Enum):
    """Task status enumeration"""
    backlog = "backlog"
    todo = "todo"
    in_progress = "in_progress"
    testing = "testing"
    done = "done"


class TaskPriority(str, enum.Enum):
    """Task priority enumeration"""
    p1 = "p1"  # Critical
    p2 = "p2"  # High
    p3 = "p3"  # Medium
    p4 = "p4"  # Low
    p5 = "p5"  # Very Low


class TaskModel(Base):
    """Task database model"""
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    sprint_id = Column(Integer, ForeignKey("sprints.id"), nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.backlog)
    priority = Column(Enum(TaskPriority), default=TaskPriority.p3)
    tags = Column(JSON, default=list)  # Store as JSON array
    due_date = Column(Date, nullable=True)
    estimated_hours = Column(Float, nullable=True)
    actual_hours = Column(Float, nullable=True)
    parent_task_id = Column(Integer, ForeignKey("tasks.id"), nullable=True)  # For subtasks
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("ProjectModel", back_populates="tasks")
    sprint = relationship("SprintModel", back_populates="tasks")
    parent_task = relationship("TaskModel", remote_side=[id], backref="subtasks")
    images = relationship("ImageModel", back_populates="task", cascade="all, delete-orphan")


class EntityType(str, enum.Enum):
    """Entity type for image attachments"""
    task = "task"
    sprint = "sprint"


class ImageModel(Base):
    """Image attachment database model"""
    __tablename__ = "images"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    file_size = Column(Integer, nullable=False)  # Size in bytes
    mime_type = Column(String(100), nullable=False)
    entity_type = Column(Enum(EntityType), nullable=False)
    entity_id = Column(Integer, nullable=False)
    thumbnail_path = Column(String(1000), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    # Dynamic relationships based on entity_type
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=True)
    sprint_id = Column(Integer, ForeignKey("sprints.id"), nullable=True)

    task = relationship("TaskModel", back_populates="images")
    sprint = relationship("SprintModel", back_populates="images")
