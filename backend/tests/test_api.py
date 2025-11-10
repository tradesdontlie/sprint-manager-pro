import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date, timedelta
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import app
from app.core.database import Base, get_db

# Create test database in memory
TEST_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="function")
def client():
    """Create test client and database"""
    # Create tables
    Base.metadata.create_all(bind=engine)

    client = TestClient(app)
    yield client

    # Drop tables after test
    Base.metadata.drop_all(bind=engine)


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data


# Project Tests
def test_create_project(client):
    """Test creating a project"""
    response = client.post("/api/v1/projects", json={
        "name": "Test Project",
        "description": "A test project",
        "color": "#FF0000"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Project"
    assert data["description"] == "A test project"
    assert data["color"] == "#FF0000"
    assert "id" in data


def test_list_projects(client):
    """Test listing projects"""
    # Create a project first
    client.post("/api/v1/projects", json={
        "name": "Test Project",
        "description": "Test"
    })

    response = client.get("/api/v1/projects")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Test Project"


def test_get_project(client):
    """Test getting a specific project"""
    # Create a project
    create_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = create_response.json()["id"]

    # Get the project
    response = client.get(f"/api/v1/projects/{project_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == project_id
    assert data["name"] == "Test Project"


def test_update_project(client):
    """Test updating a project"""
    # Create a project
    create_response = client.post("/api/v1/projects", json={
        "name": "Original Name"
    })
    project_id = create_response.json()["id"]

    # Update the project
    response = client.patch(f"/api/v1/projects/{project_id}", json={
        "name": "Updated Name"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"


def test_delete_project(client):
    """Test deleting a project"""
    # Create a project
    create_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = create_response.json()["id"]

    # Delete the project
    response = client.delete(f"/api/v1/projects/{project_id}")
    assert response.status_code == 204

    # Verify it's deleted
    get_response = client.get(f"/api/v1/projects/{project_id}")
    assert get_response.status_code == 404


def test_project_stats(client):
    """Test project statistics"""
    # Create a project
    project_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = project_response.json()["id"]

    # Get stats
    response = client.get(f"/api/v1/projects/{project_id}/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_tasks" in data
    assert "completed_tasks" in data
    assert "total_sprints" in data


# Sprint Tests
def test_create_sprint(client):
    """Test creating a sprint"""
    # Create a project first
    project_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = project_response.json()["id"]

    # Create a sprint
    today = date.today()
    end_date = today + timedelta(days=14)

    response = client.post("/api/v1/sprints", json={
        "name": "Sprint 1",
        "goal": "Complete features",
        "project_id": project_id,
        "start_date": str(today),
        "end_date": str(end_date)
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Sprint 1"
    assert data["status"] == "planning"


def test_list_sprints(client):
    """Test listing sprints"""
    # Create project and sprint
    project_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = project_response.json()["id"]

    today = date.today()
    end_date = today + timedelta(days=14)

    client.post("/api/v1/sprints", json={
        "name": "Sprint 1",
        "project_id": project_id,
        "start_date": str(today),
        "end_date": str(end_date)
    })

    response = client.get("/api/v1/sprints")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


def test_start_sprint(client):
    """Test starting a sprint"""
    # Create project and sprint
    project_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = project_response.json()["id"]

    today = date.today()
    end_date = today + timedelta(days=14)

    sprint_response = client.post("/api/v1/sprints", json={
        "name": "Sprint 1",
        "project_id": project_id,
        "start_date": str(today),
        "end_date": str(end_date)
    })
    sprint_id = sprint_response.json()["id"]

    # Start the sprint
    response = client.post(f"/api/v1/sprints/{sprint_id}/start")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "active"


def test_complete_sprint(client):
    """Test completing a sprint"""
    # Create project and sprint
    project_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = project_response.json()["id"]

    today = date.today()
    end_date = today + timedelta(days=14)

    sprint_response = client.post("/api/v1/sprints", json={
        "name": "Sprint 1",
        "project_id": project_id,
        "start_date": str(today),
        "end_date": str(end_date)
    })
    sprint_id = sprint_response.json()["id"]

    # Start and complete the sprint
    client.post(f"/api/v1/sprints/{sprint_id}/start")
    response = client.post(f"/api/v1/sprints/{sprint_id}/complete")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"


# Task Tests
def test_create_task(client):
    """Test creating a task"""
    # Create a project
    project_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = project_response.json()["id"]

    # Create a task
    response = client.post("/api/v1/tasks", json={
        "title": "Test Task",
        "description": "A test task",
        "project_id": project_id,
        "priority": "p1",
        "tags": ["bug", "urgent"]
    })
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["priority"] == "p1"
    assert "bug" in data["tags"]


def test_list_tasks(client):
    """Test listing tasks"""
    # Create project and task
    project_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = project_response.json()["id"]

    client.post("/api/v1/tasks", json={
        "title": "Test Task",
        "project_id": project_id
    })

    response = client.get("/api/v1/tasks")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


def test_update_task(client):
    """Test updating a task"""
    # Create project and task
    project_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = project_response.json()["id"]

    task_response = client.post("/api/v1/tasks", json={
        "title": "Original Title",
        "project_id": project_id
    })
    task_id = task_response.json()["id"]

    # Update the task
    response = client.patch(f"/api/v1/tasks/{task_id}", json={
        "title": "Updated Title",
        "status": "in_progress"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["status"] == "in_progress"


def test_complete_task(client):
    """Test completing a task"""
    # Create project and task
    project_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = project_response.json()["id"]

    task_response = client.post("/api/v1/tasks", json={
        "title": "Test Task",
        "project_id": project_id
    })
    task_id = task_response.json()["id"]

    # Complete the task
    response = client.post(f"/api/v1/tasks/{task_id}/complete")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "done"


def test_batch_create_tasks(client):
    """Test batch creating tasks"""
    # Create a project
    project_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = project_response.json()["id"]

    # Batch create tasks
    response = client.post("/api/v1/tasks/batch", json={
        "tasks": [
            {"title": "Task 1", "project_id": project_id},
            {"title": "Task 2", "project_id": project_id},
            {"title": "Task 3", "project_id": project_id}
        ]
    })
    assert response.status_code == 201
    data = response.json()
    assert len(data) == 3


def test_move_task(client):
    """Test moving a task to different sprint"""
    # Create project and sprint
    project_response = client.post("/api/v1/projects", json={
        "name": "Test Project"
    })
    project_id = project_response.json()["id"]

    today = date.today()
    end_date = today + timedelta(days=14)

    sprint_response = client.post("/api/v1/sprints", json={
        "name": "Sprint 1",
        "project_id": project_id,
        "start_date": str(today),
        "end_date": str(end_date)
    })
    sprint_id = sprint_response.json()["id"]

    # Create task
    task_response = client.post("/api/v1/tasks", json={
        "title": "Test Task",
        "project_id": project_id
    })
    task_id = task_response.json()["id"]

    # Move task to sprint
    response = client.post(f"/api/v1/tasks/{task_id}/move", json={
        "sprint_id": sprint_id
    })
    assert response.status_code == 200
    data = response.json()
    assert data["sprint_id"] == sprint_id


# Analytics Tests
def test_overall_stats(client):
    """Test overall statistics"""
    response = client.get("/api/v1/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_projects" in data
    assert "total_tasks" in data
    assert "completion_rate" in data


def test_velocity_stats(client):
    """Test velocity statistics"""
    response = client.get("/api/v1/stats/velocity")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_tag_stats(client):
    """Test tag statistics"""
    response = client.get("/api/v1/stats/tags")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
