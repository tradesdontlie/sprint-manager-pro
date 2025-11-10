"""
Sprint Manager Pro - Python SDK
Easy integration for Claude Code and other Python clients
"""

import requests
from typing import List, Optional, Dict, Any
from datetime import date, timedelta


class SprintManagerClient:
    """Client for interacting with Sprint Manager Pro API"""

    def __init__(self, base_url: str = "http://localhost:8000/api/v1"):
        self.base_url = base_url
        self.session = requests.Session()

    def _request(self, method: str, endpoint: str, **kwargs) -> Any:
        """Make HTTP request to API"""
        url = f"{self.base_url}{endpoint}"
        response = self.session.request(method, url, **kwargs)
        response.raise_for_status()

        if response.status_code == 204:
            return None

        return response.json()

    # Projects
    def list_projects(self) -> List[Dict]:
        """List all projects"""
        return self._request("GET", "/projects")

    def create_project(self, name: str, description: str = None, color: str = "#3B82F6") -> Dict:
        """Create a new project"""
        return self._request("POST", "/projects", json={
            "name": name,
            "description": description,
            "color": color
        })

    def get_project(self, project_id: int) -> Dict:
        """Get project by ID"""
        return self._request("GET", f"/projects/{project_id}")

    def update_project(self, project_id: int, **kwargs) -> Dict:
        """Update project"""
        return self._request("PATCH", f"/projects/{project_id}", json=kwargs)

    def delete_project(self, project_id: int) -> None:
        """Delete project"""
        return self._request("DELETE", f"/projects/{project_id}")

    def get_project_stats(self, project_id: int) -> Dict:
        """Get project statistics"""
        return self._request("GET", f"/projects/{project_id}/stats")

    # Sprints
    def list_sprints(self, status: str = None, project_id: int = None) -> List[Dict]:
        """List sprints with optional filters"""
        params = {}
        if status:
            params["status"] = status
        if project_id:
            params["project_id"] = project_id

        return self._request("GET", "/sprints", params=params)

    def create_sprint(
        self,
        name: str,
        project_id: int,
        start_date: date,
        end_date: date,
        goal: str = None
    ) -> Dict:
        """Create a new sprint"""
        return self._request("POST", "/sprints", json={
            "name": name,
            "project_id": project_id,
            "start_date": str(start_date),
            "end_date": str(end_date),
            "goal": goal
        })

    def get_current_sprint(self) -> Dict:
        """Get currently active sprint"""
        return self._request("GET", "/sprints/current")

    def get_sprint(self, sprint_id: int) -> Dict:
        """Get sprint by ID"""
        return self._request("GET", f"/sprints/{sprint_id}")

    def update_sprint(self, sprint_id: int, **kwargs) -> Dict:
        """Update sprint"""
        # Convert date objects to strings
        for key in ['start_date', 'end_date']:
            if key in kwargs and isinstance(kwargs[key], date):
                kwargs[key] = str(kwargs[key])

        return self._request("PATCH", f"/sprints/{sprint_id}", json=kwargs)

    def delete_sprint(self, sprint_id: int) -> None:
        """Delete sprint"""
        return self._request("DELETE", f"/sprints/{sprint_id}")

    def start_sprint(self, sprint_id: int) -> Dict:
        """Start a sprint"""
        return self._request("POST", f"/sprints/{sprint_id}/start")

    def complete_sprint(self, sprint_id: int) -> Dict:
        """Complete a sprint"""
        return self._request("POST", f"/sprints/{sprint_id}/complete")

    def get_sprint_stats(self, sprint_id: int) -> Dict:
        """Get sprint statistics"""
        return self._request("GET", f"/sprints/{sprint_id}/stats")

    # Tasks
    def list_tasks(
        self,
        status: str = None,
        sprint_id: int = None,
        project_id: int = None,
        priority: str = None
    ) -> List[Dict]:
        """List tasks with optional filters"""
        params = {}
        if status:
            params["status"] = status
        if sprint_id is not None:
            params["sprint_id"] = sprint_id
        if project_id:
            params["project_id"] = project_id
        if priority:
            params["priority"] = priority

        return self._request("GET", "/tasks", params=params)

    def create_task(
        self,
        title: str,
        project_id: int,
        description: str = None,
        sprint_id: int = None,
        priority: str = "p3",
        status: str = "todo",
        tags: List[str] = None,
        estimated_hours: float = None
    ) -> Dict:
        """Create a new task"""
        return self._request("POST", "/tasks", json={
            "title": title,
            "project_id": project_id,
            "description": description,
            "sprint_id": sprint_id,
            "priority": priority,
            "status": status,
            "tags": tags or [],
            "estimated_hours": estimated_hours
        })

    def get_task(self, task_id: int) -> Dict:
        """Get task by ID"""
        return self._request("GET", f"/tasks/{task_id}")

    def update_task(self, task_id: int, **kwargs) -> Dict:
        """Update task"""
        return self._request("PATCH", f"/tasks/{task_id}", json=kwargs)

    def delete_task(self, task_id: int) -> None:
        """Delete task"""
        return self._request("DELETE", f"/tasks/{task_id}")

    def complete_task(self, task_id: int) -> Dict:
        """Mark task as complete"""
        return self._request("POST", f"/tasks/{task_id}/complete")

    def move_task(self, task_id: int, sprint_id: Optional[int]) -> Dict:
        """Move task to different sprint"""
        return self._request("POST", f"/tasks/{task_id}/move", json={
            "sprint_id": sprint_id
        })

    def get_subtasks(self, task_id: int) -> List[Dict]:
        """Get all subtasks of a task"""
        return self._request("GET", f"/tasks/{task_id}/subtasks")

    def batch_create_tasks(self, tasks: List[Dict]) -> List[Dict]:
        """Create multiple tasks at once"""
        return self._request("POST", "/tasks/batch", json={"tasks": tasks})

    # Images
    def upload_task_images(self, task_id: int, file_paths: List[str]) -> List[Dict]:
        """Upload images to a task"""
        files = [("files", open(fp, "rb")) for fp in file_paths]
        try:
            response = self.session.post(
                f"{self.base_url}/tasks/{task_id}/images",
                files=files
            )
            response.raise_for_status()
            return response.json()
        finally:
            for _, f in files:
                f.close()

    def upload_sprint_images(self, sprint_id: int, file_paths: List[str]) -> List[Dict]:
        """Upload images to a sprint"""
        files = [("files", open(fp, "rb")) for fp in file_paths]
        try:
            response = self.session.post(
                f"{self.base_url}/sprints/{sprint_id}/images",
                files=files
            )
            response.raise_for_status()
            return response.json()
        finally:
            for _, f in files:
                f.close()

    def list_task_images(self, task_id: int) -> List[Dict]:
        """List all images for a task"""
        return self._request("GET", f"/tasks/{task_id}/images")

    def list_sprint_images(self, sprint_id: int) -> List[Dict]:
        """List all images for a sprint"""
        return self._request("GET", f"/sprints/{sprint_id}/images")

    def delete_image(self, image_id: int) -> None:
        """Delete an image"""
        return self._request("DELETE", f"/images/{image_id}")

    # Analytics
    def get_overall_stats(self) -> Dict:
        """Get overall system statistics"""
        return self._request("GET", "/stats")

    def get_velocity(self) -> List[Dict]:
        """Get velocity data for completed sprints"""
        return self._request("GET", "/stats/velocity")

    def get_burndown(self) -> List[Dict]:
        """Get burndown chart data for active sprint"""
        return self._request("GET", "/stats/burndown")

    def get_tag_stats(self) -> List[Dict]:
        """Get statistics by tags"""
        return self._request("GET", "/stats/tags")


# Helper functions for common workflows
def quick_setup(project_name: str, sprint_name: str, duration_weeks: int = 2) -> tuple:
    """Quick setup: create project and sprint"""
    client = SprintManagerClient()

    # Create project
    project = client.create_project(project_name)

    # Create sprint
    start_date = date.today()
    end_date = start_date + timedelta(weeks=duration_weeks)
    sprint = client.create_sprint(
        name=sprint_name,
        project_id=project["id"],
        start_date=start_date,
        end_date=end_date
    )

    # Start sprint
    sprint = client.start_sprint(sprint["id"])

    return client, project, sprint


def create_tasks_from_list(client: SprintManagerClient, project_id: int, task_titles: List[str], sprint_id: int = None) -> List[Dict]:
    """Create multiple tasks from a list of titles"""
    tasks_data = [
        {"title": title, "project_id": project_id, "sprint_id": sprint_id}
        for title in task_titles
    ]
    return client.batch_create_tasks(tasks_data)


# Example usage
if __name__ == "__main__":
    # Example: Quick setup and create tasks
    client, project, sprint = quick_setup("Trading Platform", "Q1 Sprint")

    print(f"Created project: {project['name']} (ID: {project['id']})")
    print(f"Created and started sprint: {sprint['name']} (ID: {sprint['id']})")

    # Create some tasks
    tasks = create_tasks_from_list(
        client,
        project["id"],
        [
            "Implement RSI indicator",
            "Build MACD calculation",
            "Create Bollinger Bands",
            "Write backtesting framework"
        ],
        sprint_id=sprint["id"]
    )

    print(f"\nCreated {len(tasks)} tasks:")
    for task in tasks:
        print(f"  - {task['title']} (ID: {task['id']})")

    # Get sprint stats
    stats = client.get_sprint_stats(sprint["id"])
    print(f"\nSprint Stats:")
    print(f"  Total tasks: {stats['total_tasks']}")
    print(f"  Completed: {stats['completed_tasks']}")
    print(f"  Days remaining: {stats['days_remaining']}")
