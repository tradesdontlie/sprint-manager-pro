# Sprint Manager Pro - Setup Guide

## Table of Contents
- [Quick Start with Docker](#quick-start-with-docker)
- [Development Setup](#development-setup)
- [API Documentation](#api-documentation)
- [Python SDK Usage](#python-sdk-usage)
- [Troubleshooting](#troubleshooting)

## Quick Start with Docker

The fastest way to get Sprint Manager Pro running:

```bash
# Clone the repository
git clone <repository-url>
cd sprint-manager-pro

# Start both backend and frontend
docker-compose up -d

# Wait a few seconds for services to start, then access:
# - Web UI: http://localhost:3000
# - API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

To stop the services:
```bash
docker-compose down
```

To view logs:
```bash
docker-compose logs -f
```

## Development Setup

### Backend Development

1. **Install Python 3.11+ and create virtual environment:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Start the backend server:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at http://localhost:8000
Interactive API docs at http://localhost:8000/docs

### Frontend Development

The frontend is a static HTML/CSS/JavaScript application that can be served by any web server.

**Option 1: Using Python's built-in server:**
```bash
cd frontend
python3 -m http.server 3000
```

**Option 2: Using Node.js http-server:**
```bash
cd frontend
npx http-server -p 3000
```

**Option 3: Using nginx (production-like):**
```bash
# Install nginx, then copy nginx.conf
sudo cp frontend/nginx.conf /etc/nginx/sites-available/sprint-manager
sudo ln -s /etc/nginx/sites-available/sprint-manager /etc/nginx/sites-enabled/
sudo nginx -s reload
```

## API Documentation

### Base URL
```
http://localhost:8000/api/v1
```

### Authentication
MVP version has no authentication (local-only access). Future versions will support optional API keys.

### Example API Calls

**Create a Project:**
```bash
curl -X POST http://localhost:8000/api/v1/projects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Trading Platform",
    "description": "Build a trading indicator platform",
    "color": "#3B82F6"
  }'
```

**Create a Sprint:**
```bash
curl -X POST http://localhost:8000/api/v1/sprints \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Q1 Sprint",
    "goal": "Build core indicators",
    "project_id": 1,
    "start_date": "2025-01-20",
    "end_date": "2025-02-03"
  }'
```

**Create a Task:**
```bash
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Implement RSI indicator",
    "description": "Build RSI with 14-period default",
    "project_id": 1,
    "sprint_id": 1,
    "priority": "p1",
    "tags": ["indicator", "feature"]
  }'
```

**Get Sprint Statistics:**
```bash
curl http://localhost:8000/api/v1/sprints/1/stats
```

**Upload Image to Task:**
```bash
curl -X POST http://localhost:8000/api/v1/tasks/1/images \
  -F "files=@chart.png"
```

### Complete API Reference
Visit http://localhost:8000/docs for interactive API documentation with all endpoints, parameters, and response schemas.

## Python SDK Usage

Sprint Manager Pro includes a Python SDK (`sprint_manager_sdk.py`) for easy integration with Claude Code and other Python applications.

### Basic Usage

```python
from sprint_manager_sdk import SprintManagerClient

# Initialize client
client = SprintManagerClient("http://localhost:8000/api/v1")

# Create a project
project = client.create_project(
    name="Trading Platform",
    description="Build indicators and backtesting tools"
)

# Create a sprint
from datetime import date, timedelta
start = date.today()
end = start + timedelta(weeks=2)

sprint = client.create_sprint(
    name="Q1 Development",
    project_id=project["id"],
    start_date=start,
    end_date=end,
    goal="Complete core features"
)

# Start the sprint
sprint = client.start_sprint(sprint["id"])

# Create tasks
task = client.create_task(
    title="Build RSI indicator",
    project_id=project["id"],
    sprint_id=sprint["id"],
    priority="p1",
    tags=["indicator", "trading"]
)

# Get sprint statistics
stats = client.get_sprint_stats(sprint["id"])
print(f"Progress: {stats['completion_rate']}%")
print(f"Tasks: {stats['completed_tasks']}/{stats['total_tasks']}")
```

### Quick Setup Helper

```python
from sprint_manager_sdk import quick_setup, create_tasks_from_list

# Quick setup: create project and sprint
client, project, sprint = quick_setup("Trading Platform", "Q1 Sprint", duration_weeks=2)

# Create multiple tasks at once
task_titles = [
    "Implement RSI indicator",
    "Build MACD calculation",
    "Create Bollinger Bands",
    "Write backtesting framework",
    "Build data pipeline"
]

tasks = create_tasks_from_list(client, project["id"], task_titles, sprint["id"])
print(f"Created {len(tasks)} tasks")
```

### Advanced Usage

```python
# Batch create tasks
tasks = client.batch_create_tasks([
    {"title": "Task 1", "project_id": 1, "priority": "p1"},
    {"title": "Task 2", "project_id": 1, "priority": "p2"},
    {"title": "Task 3", "project_id": 1, "priority": "p3"}
])

# Upload images
client.upload_task_images(task_id=42, file_paths=["chart.png", "diagram.jpg"])

# Get analytics
overall_stats = client.get_overall_stats()
velocity = client.get_velocity()
tag_stats = client.get_tag_stats()

# Move task to different sprint
client.move_task(task_id=5, sprint_id=2)

# Complete a task
client.complete_task(task_id=5)
```

## Claude Code Integration

Sprint Manager Pro is designed to work seamlessly with Claude Code. Here are some example interactions:

**Create tasks from a requirements document:**
```python
# You: "Read requirements.md and create tasks for each feature"

from sprint_manager_sdk import SprintManagerClient

client = SprintManagerClient()

# Read requirements file
with open("requirements.md") as f:
    requirements = f.read()

# Parse requirements and create tasks
# (Claude will intelligently extract features and create appropriate tasks)
```

**Generate and attach charts:**
```python
# You: "Generate a velocity chart and attach it to sprint 1"

import matplotlib.pyplot as plt
from sprint_manager_sdk import SprintManagerClient

client = SprintManagerClient()
velocity_data = client.get_velocity()

# Create chart
plt.figure(figsize=(10, 6))
# ... create chart ...
plt.savefig("velocity_chart.png")

# Upload to sprint
client.upload_sprint_images(sprint_id=1, file_paths=["velocity_chart.png"])
```

## Troubleshooting

### Port Already in Use

If you get "port already in use" errors:

```bash
# Kill process on port 8000
sudo lsof -t -i tcp:8000 | xargs kill -9

# Kill process on port 3000
sudo lsof -t -i tcp:3000 | xargs kill -9
```

### Database Issues

If you encounter database errors:

```bash
# Stop services
docker-compose down

# Remove data volume
docker volume rm sprint-manager-pro_data

# Restart
docker-compose up -d
```

For development:
```bash
# Remove local database
rm -f data/tasks.db

# Restart backend (it will recreate the database)
uvicorn main:app --reload
```

### CORS Issues

If you're accessing the API from a different origin, update `backend/app/core/config.py`:

```python
CORS_ORIGINS: list = [
    "http://localhost:3000",
    "http://localhost:8000",
    "http://your-custom-domain.com"  # Add your domain
]
```

### Frontend Can't Connect to API

1. Check backend is running: `curl http://localhost:8000/health`
2. Check CORS settings in `backend/app/core/config.py`
3. Update API URL in `frontend/src/api.js` if using different host/port

### Docker Build Fails

Clear Docker cache and rebuild:
```bash
docker-compose down
docker system prune -a
docker-compose build --no-cache
docker-compose up -d
```

## Data Backup

Your data is stored in:
- **Docker:** `data/` volume
- **Development:** `backend/data/tasks.db` (SQLite database) and `backend/data/uploads/` (images)

To backup:
```bash
# Create backup directory
mkdir -p backups

# Backup database and uploads
cp -r data/ backups/backup-$(date +%Y%m%d-%H%M%S)/
```

To restore:
```bash
# Stop services
docker-compose down

# Restore data
cp -r backups/backup-YYYYMMDD-HHMMSS/* data/

# Restart
docker-compose up -d
```

## Environment Variables

Create a `.env` file in the root directory (copy from `.env.example`):

```env
# Database
DATABASE_URL=sqlite:///./data/tasks.db

# File Upload
UPLOAD_DIR=./data/uploads
MAX_UPLOAD_SIZE=10485760

# CORS Origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

## Performance Tuning

### Database Optimization

For better performance with large datasets:

1. Enable WAL mode for SQLite (already enabled in production)
2. Regular vacuum: `sqlite3 data/tasks.db "VACUUM;"`
3. Analyze tables: `sqlite3 data/tasks.db "ANALYZE;"`

### File Upload Limits

Adjust in `backend/app/core/config.py`:
```python
MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
```

## Security Considerations

**MVP (Current):**
- No authentication
- Designed for local-only use
- No external network access required

**Future Enhancements:**
- API key authentication
- Optional remote access with HTTPS
- User management and permissions
- OAuth integration

For now, **do not expose to the public internet** - use only on localhost or trusted local network.

## Next Steps

1. Visit http://localhost:3000 to access the web UI
2. Create your first project
3. Create a sprint and start planning
4. Add tasks and manage your workflow
5. Try the Python SDK for automation
6. Check out the PRD.md for roadmap and future features

## Getting Help

- Check the [PRD.md](PRD.md) for feature specifications
- Visit http://localhost:8000/docs for API documentation
- Review example code in `sprint_manager_sdk.py`
- Check logs: `docker-compose logs -f` or `uvicorn` console output

Enjoy using Sprint Manager Pro!
