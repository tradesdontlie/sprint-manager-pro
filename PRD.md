# Product Requirements Document (PRD)

## **Sprint Manager Pro - Local Task & Project Management System**

---

## **1. Product Overview**

### **1.1 Vision**
A locally-hosted, API-first task and sprint management system that enables developers to manage their workflow through multiple interfaces (Web UI, API, AI assistants) with complete data ownership and privacy.

### **1.2 Problem Statement**
- Existing tools (Jira, Trello) require internet connectivity and subscriptions
- No easy programmatic access for AI assistants like Claude Code
- Trading/financial development requires private, local data storage
- Need seamless integration between visual management and code-driven automation

### **1.3 Target User**
- Solo developers and small teams
- Trading platform developers
- Anyone needing local-first project management
- Users who want AI-assisted task management

---

## **2. Goals & Success Metrics**

### **Primary Goals**
1. Enable 100% local operation with zero external dependencies
2. Provide API-first architecture for programmatic access
3. Support both visual (Web UI) and programmatic (API) workflows
4. Maintain data persistence and reliability

### **Success Metrics**
- Setup time < 5 minutes
- API response time < 100ms
- Zero data loss across restarts
- Claude Code can perform 100% of UI operations via API

---

## **3. Core Features**

### **3.1 Sprint Management**
**Description:** Organize work into time-boxed iterations (sprints)

**Features:**
- Create sprints with configurable duration (1-4 weeks)
- Set sprint goals and objectives
- Track sprint start/end dates
- Sprint status: Planning, Active, Completed, Archived
- Sprint velocity tracking
- Attach multiple images to sprints (architecture diagrams, roadmaps)

**User Stories:**
- As a user, I want to create a 2-week sprint so I can organize my indicator development work
- As Claude Code, I want to query the current active sprint via API
- As a user, I want to attach workflow diagrams to my sprint planning

### **3.2 Task Management**
**Description:** Granular work items within sprints or backlog

**Features:**
- Create, read, update, delete tasks
- Task properties:
  - Title & description
  - Status: Backlog, To Do, In Progress, Testing, Done
  - Priority: P1 (Critical) to P5 (Low)
  - Tags: bug, feature, research, backtest, data, etc.
  - Assignee (for future team features)
  - Due date
  - Estimated time
  - Actual time spent
- Move tasks between sprints
- Attach multiple images per task (screenshots, charts, diagrams)
- Subtasks support
- Task dependencies (blockers)

**User Stories:**
- As a user, I want to create a task for "Build RSI indicator" with P1 priority
- As Claude Code, I want to automatically create 10 tasks from a requirements document
- As a user, I want to attach backtest result charts to my indicator tasks

### **3.3 Project Management**
**Description:** High-level organization of related work

**Features:**
- Create projects (e.g., "Trading Platform", "Indicators", "Data Pipeline")
- Assign tasks and sprints to projects
- Project-level metrics and reporting
- Project tags and categorization
- Long-term roadmap view

**User Stories:**
- As a user, I want to track all indicator-related work under one project
- As a user, I want to see progress across all my trading platform projects

### **3.4 Image & Attachment Management**
**Description:** Visual documentation for tasks and sprints

**Features:**
- Upload multiple images per task/sprint
- Supported formats: PNG, JPG, GIF, SVG, PDF
- Image gallery view
- Thumbnail generation
- Full-size image viewer
- Drag-and-drop upload in Web UI
- API upload via multipart/form-data

**User Stories:**
- As Claude Code, I want to generate a chart and attach it to a task
- As a user, I want to upload bug screenshots to track issues visually
- As a user, I want to view all images attached to a sprint

### **3.5 Reporting & Analytics**
**Description:** Insights into productivity and progress

**Features:**
- Sprint burndown charts
- Velocity tracking
- Task completion rates
- Time tracking reports
- Tag-based analytics
- Export to CSV/JSON

---

## **4. Technical Architecture**

### **4.1 Tech Stack**

**Backend:**
- **Framework:** FastAPI (Python 3.11+)
- **Database:** SQLite with proper indexing
- **ORM:** SQLAlchemy
- **Validation:** Pydantic
- **Storage:** Local filesystem for images

**Frontend:**
- **Option A (MVP):** Simple HTML/CSS/Vanilla JS
- **Option B (Enhanced):** React with Vite
- **Styling:** Tailwind CSS
- **State Management:** React Context or Zustand

**Infrastructure:**
- **Containerization:** Docker + Docker Compose
- **Reverse Proxy:** Nginx (optional)
- **Volumes:** Persistent storage for DB and uploads

### **4.2 System Architecture**

```
┌─────────────────────────────────────────────┐
│           Client Layer                       │
├─────────────────────────────────────────────┤
│  Web UI          Claude Code       API      │
│  (Browser)       (Terminal)     (External)  │
└────────┬─────────────┬──────────────┬───────┘
         │             │              │
         └─────────────┴──────────────┘
                       │
         ┌─────────────▼──────────────┐
         │      FastAPI Backend       │
         │    (REST API Endpoints)    │
         └─────────────┬──────────────┘
                       │
         ┌─────────────▼──────────────┐
         │      Business Logic        │
         │  (Services & Controllers)  │
         └─────────────┬──────────────┘
                       │
         ┌─────────────▼──────────────┐
         │      Data Layer            │
         ├────────────────────────────┤
         │  SQLite DB  │  File System │
         │  (tasks.db) │  (uploads/)  │
         └─────────────────────────────┘
```

### **4.3 Data Models**

```python
Project
├── id: int
├── name: str
├── description: str
├── color: str
├── created_at: datetime
└── updated_at: datetime

Sprint
├── id: int
├── name: str
├── goal: str
├── project_id: int (FK)
├── start_date: date
├── end_date: date
├── status: enum (planning, active, completed, archived)
├── created_at: datetime
└── updated_at: datetime

Task
├── id: int
├── title: str
├── description: text
├── project_id: int (FK)
├── sprint_id: int (FK, nullable)
├── status: enum (backlog, todo, in_progress, testing, done)
├── priority: enum (p1, p2, p3, p4, p5)
├── tags: json
├── due_date: date (nullable)
├── estimated_hours: float (nullable)
├── actual_hours: float (nullable)
├── parent_task_id: int (FK, nullable) # for subtasks
├── created_at: datetime
└── updated_at: datetime

Image
├── id: int
├── filename: str
├── file_path: str
├── file_size: int
├── mime_type: str
├── entity_type: enum (task, sprint)
├── entity_id: int
├── uploaded_at: datetime
└── thumbnail_path: str (nullable)
```

---

## **5. API Specifications**

### **5.1 Base URL**
```
http://localhost:8000/api/v1
```

### **5.2 Authentication**
- **Phase 1 (MVP):** No authentication (local-only)
- **Phase 2:** Optional API key for remote access

### **5.3 Core Endpoints**

#### **Projects**
```
GET    /projects              # List all projects
POST   /projects              # Create project
GET    /projects/{id}         # Get project details
PATCH  /projects/{id}         # Update project
DELETE /projects/{id}         # Delete project
GET    /projects/{id}/stats   # Project statistics
```

#### **Sprints**
```
GET    /sprints               # List sprints (?status=active&project_id=1)
POST   /sprints               # Create sprint
GET    /sprints/{id}          # Get sprint details
PATCH  /sprints/{id}          # Update sprint
DELETE /sprints/{id}          # Delete sprint
GET    /sprints/current       # Get active sprint
POST   /sprints/{id}/start    # Start sprint
POST   /sprints/{id}/complete # Complete sprint
GET    /sprints/{id}/stats    # Sprint burndown & velocity
```

#### **Tasks**
```
GET    /tasks                 # List tasks (?status=todo&sprint_id=1&project_id=1)
POST   /tasks                 # Create task
GET    /tasks/{id}            # Get task details
PATCH  /tasks/{id}            # Update task
DELETE /tasks/{id}            # Delete task
POST   /tasks/{id}/complete   # Mark complete
POST   /tasks/{id}/move       # Move to different sprint
GET    /tasks/{id}/subtasks   # Get subtasks
POST   /tasks/batch           # Create multiple tasks
```

#### **Images**
```
POST   /tasks/{id}/images              # Upload image(s) to task
GET    /tasks/{id}/images              # List task images
POST   /sprints/{id}/images            # Upload image(s) to sprint
GET    /sprints/{id}/images            # List sprint images
GET    /images/{id}                    # Get image file
GET    /images/{id}/thumbnail          # Get thumbnail
DELETE /images/{id}                    # Delete image
```

#### **Analytics**
```
GET    /stats                          # Overall stats
GET    /stats/velocity                 # Velocity over time
GET    /stats/burndown                 # Current sprint burndown
GET    /stats/tags                     # Task distribution by tags
```

### **5.4 Sample API Request/Response**

**Create Task:**
```bash
POST /api/v1/tasks
Content-Type: application/json

{
  "title": "Implement RSI indicator",
  "description": "Build RSI calculation with 14-period default",
  "project_id": 1,
  "sprint_id": 3,
  "priority": "p1",
  "tags": ["indicator", "feature"],
  "estimated_hours": 8
}

Response 201:
{
  "id": 42,
  "title": "Implement RSI indicator",
  "status": "todo",
  "created_at": "2025-01-15T10:30:00Z",
  "url": "/api/v1/tasks/42"
}
```

**Upload Image:**
```bash
POST /api/v1/tasks/42/images
Content-Type: multipart/form-data

file: rsi_backtest_chart.png

Response 201:
{
  "id": 15,
  "filename": "rsi_backtest_chart.png",
  "url": "/api/v1/images/15",
  "thumbnail_url": "/api/v1/images/15/thumbnail"
}
```

---

## **6. User Interface (Web UI)**

### **6.1 Views**

**Dashboard:**
- Active sprint overview
- Today's tasks
- Quick stats (velocity, completion rate)
- Recent activity

**Sprint Board (Kanban):**
- Columns: Backlog | To Do | In Progress | Testing | Done
- Drag-and-drop task cards
- Task filtering by tag/priority
- Image thumbnails on cards

**Sprint List:**
- All sprints with status indicators
- Sprint goals and dates
- Quick actions (start, complete, archive)

**Task Detail:**
- Full description
- Image gallery
- Subtasks list
- Time tracking
- Comments (future)

**Projects View:**
- Project cards with progress
- Task distribution
- Sprint timeline

**Analytics Dashboard:**
- Burndown charts
- Velocity graphs
- Tag distribution
- Time tracking reports

### **6.2 Key UI Features**
- Responsive design (desktop focus, mobile functional)
- Dark mode support
- Keyboard shortcuts
- Real-time updates (WebSocket future enhancement)
- Drag-and-drop everywhere

---

## **7. Deployment & Setup**

### **7.1 Docker Compose Setup**

```yaml
version: '3.8'

services:
  api:
    build: ./backend
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
    environment:
      - DATABASE_URL=sqlite:///data/tasks.db
      - UPLOAD_DIR=/app/data/uploads
    restart: unless-stopped

  web:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - API_URL=http://localhost:8000
    depends_on:
      - api
    restart: unless-stopped

volumes:
  data:
```

### **7.2 Quick Start**
```bash
# Clone or create project
git clone <repo> sprint-manager
cd sprint-manager

# Start services
docker-compose up -d

# Access
# Web UI: http://localhost:3000
# API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### **7.3 Development Mode**
```bash
# Backend hot-reload
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend hot-reload
cd frontend
npm install
npm run dev
```

---

## **8. Claude Code Integration**

### **8.1 Usage Patterns**

**Natural Language → API:**
```
You: "Create a new sprint for Q1 indicator development"

Claude Code:
import requests
API = "http://localhost:8000/api/v1"
sprint = requests.post(f"{API}/sprints", json={
    "name": "Q1 Indicator Development",
    "goal": "Build RSI, MACD, and Bollinger Bands",
    "start_date": "2025-01-20",
    "end_date": "2025-02-03",
    "project_id": 1
}).json()
print(f"Created sprint {sprint['id']}: {sprint['name']}")
```

**Automated Task Creation:**
```
You: "Read my requirements.md and create tasks for each feature"

Claude Code:
# Reads file, parses requirements, creates tasks via API
# Automatically assigns priorities, tags, estimates
```

**Chart Generation & Attachment:**
```
You: "Generate RSI backtest chart and attach to task 42"

Claude Code:
# Generates chart using matplotlib
# Uploads via /tasks/42/images endpoint
```

### **8.2 Helper Scripts**
Provide Python SDK wrapper:
```python
# sprint_cli.py
from sprint_manager import SprintManager

sm = SprintManager("http://localhost:8000")

# Simple interface
sprint = sm.create_sprint("Q1 Goals", duration_weeks=2)
task = sm.create_task("Build RSI", sprint_id=sprint.id)
task.attach_image("chart.png")
task.complete()
```

---

## **9. Future Enhancements (Roadmap)**

### **Phase 2 (Post-MVP)**
- [ ] Push notifications to mobile
  - Integration with Pushover/Pushbullet/Telegram
  - Configurable notification rules
  - Due date reminders
- [ ] Comments on tasks
- [ ] Task time tracking (start/stop timer)
- [ ] Recurring tasks
- [ ] Task templates

### **Phase 3**
- [ ] Multi-user support with permissions
- [ ] Real-time collaboration (WebSocket)
- [ ] Calendar view
- [ ] Gantt chart view
- [ ] Integration with Git (auto-create tasks from commits)

### **Phase 4**
- [ ] Mobile app (React Native)
- [ ] Desktop app (Electron)
- [ ] Email notifications
- [ ] Slack/Discord integration
- [ ] Voice commands via LLM

---

## **10. Non-Functional Requirements**

### **Performance**
- API response time: < 100ms (95th percentile)
- Image upload: < 5s for 10MB file
- Web UI load time: < 2s
- Support 10,000+ tasks without degradation

### **Reliability**
- Zero data loss on crashes
- Automatic database backups
- Graceful error handling
- Transaction safety

### **Security**
- Input validation on all endpoints
- File upload restrictions (size, type)
- SQL injection prevention (parameterized queries)
- XSS protection

### **Usability**
- < 5 minute setup time
- Intuitive UI requiring no documentation
- Clear error messages
- Comprehensive API documentation

---

## **11. Success Criteria**

### **MVP Launch Checklist**
- [ ] Core CRUD operations for Projects, Sprints, Tasks
- [ ] Image upload and display working
- [ ] Web UI with Kanban board
- [ ] Complete API documentation
- [ ] Docker deployment working
- [ ] Claude Code can perform all operations via API
- [ ] Data persists across restarts

### **Metrics for Success**
- User can set up in < 5 minutes
- Claude Code successfully manages 100% of workflow via API
- Zero reported data loss incidents
- User satisfaction: "This solved my workflow problems"

---

## **12. Open Questions**

1. Should we support file attachments beyond images? (PDFs, Excel, code files)
2. Multi-user from day 1 or add later?
3. Should tasks support Markdown in descriptions?
4. Database migration strategy as schema evolves?
5. Should we support importing from Trello/Jira?

---

## **Approval & Sign-off**

**Approved by:** [Your Name]  
**Date:** [Date]  
**Version:** 1.0  

---

**Ready to build? Let's start with the MVP! 🚀**