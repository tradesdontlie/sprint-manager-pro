# Sprint Manager Pro - Claude Code Configuration

## Project Overview
This is Sprint Manager Pro - a local-first task and sprint management system designed for developers. The system features an API-first architecture built with FastAPI, enabling programmatic access for AI assistants like Claude Code.

## Project Context
- **Purpose**: Local, privacy-focused alternative to Jira/Trello with full AI assistant integration
- **Target Users**: Solo developers, small teams, trading platform developers
- **Key Feature**: 100% local operation with zero external dependencies
- **Tech Stack**: FastAPI (Python 3.11+), SQLite, React (or Vanilla JS), Docker

## Architecture
The system follows a three-tier architecture:
1. **Client Layer**: Web UI, Claude Code terminal access, External API consumers
2. **API Layer**: FastAPI REST endpoints (see PRD.md section 5 for complete API specs)
3. **Data Layer**: SQLite database + local filesystem for image storage

## Key Files
- **PRD.md**: Complete Product Requirements Document with all specifications
- **Database Models**: Project, Sprint, Task, Image (see PRD.md section 4.3)
- **API Base URL**: http://localhost:8000/api/v1 (when running)

## Development Guidelines

### Code Standards
- Follow PEP 8 for Python code
- Use Pydantic for request/response validation
- Always use parameterized queries to prevent SQL injection
- Validate file uploads (type, size) for security
- Handle errors gracefully with clear messages

### API Design Principles
- RESTful design with proper HTTP methods
- Consistent response formats
- Include pagination for list endpoints
- Use proper HTTP status codes
- Provide comprehensive OpenAPI documentation

### When Working on This Project
1. **Reference the PRD**: Always check PRD.md for requirements and specifications
2. **API-First Mindset**: Every feature must be accessible via API
3. **Local-First**: No external dependencies required to run the system
4. **Data Integrity**: Use transactions and ensure data persists across restarts
5. **Claude Code Integration**: Test that features work via programmatic access

## Common Tasks
- **Creating endpoints**: Follow patterns in PRD.md section 5.3
- **Database changes**: Update models in PRD.md section 4.3 first
- **Adding features**: Check PRD.md section 3 for requirements
- **Docker deployment**: See PRD.md section 7 for setup

## Project Goals
- Setup time < 5 minutes
- API response time < 100ms
- Zero data loss across restarts
- 100% feature parity between UI and API access

## Success Metrics
The MVP is complete when:
- [ ] Core CRUD operations work for Projects, Sprints, Tasks
- [ ] Image upload and display functional
- [ ] Web UI with Kanban board operational
- [ ] API documentation complete
- [ ] Docker deployment working
- [ ] Claude Code can perform all operations via API
- [ ] Data persists across restarts
