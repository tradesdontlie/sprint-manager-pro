# Sprint Manager Pro

> A local-first task and sprint management system built for developers who value privacy, API access, and AI integration.

## Overview

Sprint Manager Pro is a self-hosted alternative to Jira and Trello that runs entirely on your local machine. Built with an API-first architecture, it enables seamless integration with AI assistants like Claude Code for automated task management and workflow optimization.

## Key Features

- **100% Local Operation**: Zero external dependencies, complete data ownership
- **API-First Architecture**: Full programmatic access via REST API
- **Sprint Management**: Time-boxed iterations with velocity tracking
- **Task Organization**: Flexible task management with priorities, tags, and dependencies
- **Image Attachments**: Visual documentation for tasks and sprints
- **AI Assistant Ready**: Built for integration with Claude Code and other AI tools
- **Multi-Interface**: Web UI, API, and CLI access

## Tech Stack

- **Backend**: FastAPI (Python 3.11+)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: React (or Vanilla JS for MVP)
- **Deployment**: Docker + Docker Compose
- **Styling**: Tailwind CSS

## Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/sprint-manager-pro.git
cd sprint-manager-pro

# Start with Docker Compose
docker-compose up -d

# Access the application
# Web UI: http://localhost:3000
# API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Development Setup

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## Documentation

See [PRD.md](PRD.md) for complete product requirements and specifications.

## API Usage

```python
import requests

API = "http://localhost:8000/api/v1"

# Create a sprint
sprint = requests.post(f"{API}/sprints", json={
    "name": "Q1 Development",
    "goal": "Build core features",
    "start_date": "2025-01-20",
    "end_date": "2025-02-03",
    "project_id": 1
}).json()

# Create a task
task = requests.post(f"{API}/tasks", json={
    "title": "Implement user authentication",
    "priority": "p1",
    "sprint_id": sprint["id"],
    "tags": ["feature", "security"]
}).json()
```

## Claude Code Integration

Sprint Manager Pro is designed to work seamlessly with Claude Code:

```
You: "Create 10 tasks from my requirements.md file"
Claude: *reads file, creates tasks via API*

You: "Show me sprint progress"
Claude: *queries API, generates visual report*

You: "Move all testing tasks to next sprint"
Claude: *updates tasks via API*
```

## Project Status

🚧 **In Development** - MVP Phase

See the [PRD.md](PRD.md) for detailed roadmap and feature specifications.

## Contributing

This is currently a personal project. Feel free to fork and adapt for your needs!

## License

MIT License - see LICENSE file for details

## Author

Built for developers who want complete control over their task management workflow.

---

**Questions?** Check out the [PRD.md](PRD.md) for detailed specifications and architecture.
