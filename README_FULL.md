# Sprint Manager Pro

> A local-first task and sprint management system built for developers who value privacy, API access, and AI integration.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)

## 🎯 Overview

Sprint Manager Pro is a **self-hosted alternative to Jira and Trello** that runs entirely on your local machine. Built with an **API-first architecture**, it enables seamless integration with AI assistants like Claude Code for automated task management and workflow optimization.

Perfect for solo developers, small teams, and anyone who wants **complete data ownership** without cloud dependencies.

## ✨ Key Features

- 🏠 **100% Local Operation** - Zero external dependencies, complete data ownership
- 🚀 **API-First Architecture** - Full programmatic access via REST API
- 📊 **Sprint Management** - Time-boxed iterations with velocity tracking
- ✅ **Task Organization** - Flexible task management with priorities, tags, and dependencies
- 🖼️ **Image Attachments** - Visual documentation for tasks and sprints (charts, diagrams, screenshots)
- 🤖 **AI Assistant Ready** - Built for integration with Claude Code and other AI tools
- 🎨 **Multi-Interface** - Web UI, REST API, and Python SDK
- 📈 **Analytics & Reporting** - Burndown charts, velocity tracking, tag statistics

## 🛠️ Tech Stack

**Backend:**
- FastAPI (Python 3.11+)
- SQLite with SQLAlchemy ORM
- Pydantic for validation
- Pillow for image processing

**Frontend:**
- Vanilla JavaScript (ES6+)
- Tailwind CSS
- Font Awesome icons

**Deployment:**
- Docker + Docker Compose
- Nginx for frontend serving

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <your-repo-url>
cd sprint-manager-pro

# Start both backend and frontend
docker-compose up -d

# Access the application
# Web UI:   http://localhost:3000
# API:      http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Development Setup

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
python3 -m http.server 3000
# Or use any static file server
```

Visit http://localhost:3000 to access the web interface!

## 📚 Documentation

- **[SETUP.md](SETUP.md)** - Complete setup and configuration guide
- **[PRD.md](PRD.md)** - Product requirements and specifications
- **[examples/](examples/)** - Example scripts and usage patterns

## 💻 Python SDK Usage

Sprint Manager Pro includes a powerful Python SDK for easy automation:

```python
from sprint_manager_sdk import SprintManagerClient, quick_setup

# Quick setup: create project and sprint
client, project, sprint = quick_setup("My Project", "Sprint 1", duration_weeks=2)

# Create tasks
task = client.create_task(
    title="Build authentication system",
    project_id=project["id"],
    sprint_id=sprint["id"],
    priority="p1",
    tags=["feature", "security"]
)

# Get sprint statistics
stats = client.get_sprint_stats(sprint["id"])
print(f"Progress: {stats['completion_rate']}%")
```

Run the example script:
```bash
python3 examples/example_usage.py
```

## 🔌 REST API Examples

**Create a Project:**
```bash
curl -X POST http://localhost:8000/api/v1/projects \
  -H "Content-Type: application/json" \
  -d '{"name": "Trading Platform", "color": "#3B82F6"}'
```

**Create a Sprint:**
```bash
curl -X POST http://localhost:8000/api/v1/sprints \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Q1 Sprint",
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
    "project_id": 1,
    "priority": "p1",
    "tags": ["indicator", "feature"]
  }'
```

Visit http://localhost:8000/docs for interactive API documentation!

## 🤖 Claude Code Integration

Sprint Manager Pro is designed to work seamlessly with Claude Code:

**Example workflows:**

```
You: "Create 10 tasks from my requirements.md file"
Claude: *reads file, extracts features, creates tasks via API*

You: "Show me sprint progress and create a burndown chart"
Claude: *queries API, generates matplotlib chart, attaches to sprint*

You: "Move all P1 tasks to the next sprint"
Claude: *filters tasks, updates sprint assignments via API*
```

The Python SDK makes it trivial for Claude Code to:
- Parse requirements documents and create tasks
- Generate and attach charts/visualizations
- Automate sprint planning and task assignment
- Track progress and generate reports

## 📊 Features Showcase

### Dashboard
- Overview of active sprint
- Task statistics (total, completed, in progress)
- Recent tasks list
- Quick access to all views

### Kanban Board
- Drag-and-drop task cards (visual representation)
- Columns: Backlog → To Do → In Progress → Testing → Done
- Color-coded priorities
- Tag filtering

### Sprint Management
- Create and manage sprints
- Track sprint velocity
- Burndown charts
- Start/complete sprint workflows

### Analytics
- Overall system statistics
- Velocity tracking across sprints
- Tag distribution
- Completion rates

### Task Management
- Full CRUD operations
- Priorities (P1-P5)
- Tags and labels
- Subtasks support
- Image attachments
- Due dates and time tracking

## 📁 Project Structure

```
sprint-manager-pro/
├── backend/
│   ├── app/
│   │   ├── core/          # Configuration and database
│   │   ├── models/        # SQLAlchemy models
│   │   ├── routes/        # API endpoints
│   │   ├── schemas/       # Pydantic schemas
│   │   └── services/      # Business logic
│   ├── tests/             # API tests
│   ├── main.py            # FastAPI application
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api.js         # API client
│   │   └── app.js         # Application logic
│   ├── styles/            # CSS styles
│   ├── index.html         # Main HTML
│   └── Dockerfile
├── examples/
│   └── example_usage.py   # SDK examples
├── data/                  # SQLite DB and uploads (auto-created)
├── docker-compose.yml
├── sprint_manager_sdk.py  # Python SDK
├── PRD.md                 # Product requirements
├── SETUP.md               # Setup guide
└── README.md
```

## 🧪 Testing

Run the test suite:
```bash
cd backend
pytest tests/ -v
```

Test coverage includes:
- Project CRUD operations
- Sprint management and lifecycle
- Task operations (including batch create, move, subtasks)
- Analytics endpoints
- All HTTP status codes

## 🔒 Security Note

**Current MVP version:**
- No authentication (designed for local-only use)
- Do not expose to public internet
- Use only on localhost or trusted local network

**Future enhancements:**
- API key authentication
- Optional remote access with HTTPS
- User management and permissions

## 🗺️ Roadmap

**Phase 1: MVP (Current)**
- ✅ Core CRUD operations
- ✅ Web UI with Kanban board
- ✅ Python SDK
- ✅ Docker deployment

**Phase 2:**
- [ ] Push notifications (Pushover/Pushbullet/Telegram)
- [ ] Comments on tasks
- [ ] Time tracking (start/stop timer)
- [ ] Task templates

**Phase 3:**
- [ ] Multi-user support
- [ ] Real-time collaboration (WebSocket)
- [ ] Calendar and Gantt views
- [ ] Git integration

See [PRD.md](PRD.md) for complete roadmap.

## 🤝 Contributing

This is currently a personal project, but contributions are welcome! Feel free to:
- Report bugs via GitHub issues
- Submit feature requests
- Fork and adapt for your needs

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 💡 Why Sprint Manager Pro?

**For solo developers:**
- No subscription fees
- Complete privacy and data ownership
- Fast and lightweight
- Works offline

**For small teams:**
- Easy to self-host
- No user limits
- Customize to your workflow
- Integrate with your tools

**For AI-assisted development:**
- API-first design
- Python SDK included
- Perfect for Claude Code integration
- Automate your entire workflow

## 📞 Support

- 📖 Check [SETUP.md](SETUP.md) for setup help
- 🔍 Review [PRD.md](PRD.md) for features
- 💻 See [examples/](examples/) for code examples
- 🌐 Visit http://localhost:8000/docs for API docs

---

**Built for developers who want complete control over their task management workflow.**

⭐ Star this repo if you find it useful!
