#!/usr/bin/env python3
"""
Example usage of Sprint Manager Pro Python SDK
This script demonstrates how to use the SDK for common workflows
"""

import sys
import os

# Add parent directory to path to import SDK
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sprint_manager_sdk import SprintManagerClient, quick_setup, create_tasks_from_list
from datetime import date, timedelta


def example_1_quick_start():
    """Example 1: Quick start with helper functions"""
    print("="*60)
    print("Example 1: Quick Start")
    print("="*60)

    # Quick setup creates project and sprint in one call
    client, project, sprint = quick_setup(
        "Trading Platform",
        "Q1 Sprint 2025",
        duration_weeks=2
    )

    print(f"✓ Created project: {project['name']} (ID: {project['id']})")
    print(f"✓ Created and started sprint: {sprint['name']} (ID: {sprint['id']})")

    # Create tasks from a list
    task_titles = [
        "Implement RSI indicator",
        "Build MACD calculation",
        "Create Bollinger Bands",
        "Write backtesting framework",
        "Build data pipeline"
    ]

    tasks = create_tasks_from_list(client, project["id"], task_titles, sprint_id=sprint["id"])

    print(f"✓ Created {len(tasks)} tasks")
    for task in tasks:
        print(f"  - {task['title']} (ID: {task['id']})")

    # Get sprint statistics
    stats = client.get_sprint_stats(sprint["id"])
    print(f"\nSprint Statistics:")
    print(f"  Total tasks: {stats['total_tasks']}")
    print(f"  Completed: {stats['completed_tasks']}")
    print(f"  In progress: {stats['in_progress_tasks']}")
    print(f"  Days remaining: {stats['days_remaining']}")


def example_2_detailed_workflow():
    """Example 2: Detailed workflow with all features"""
    print("\n" + "="*60)
    print("Example 2: Detailed Workflow")
    print("="*60)

    client = SprintManagerClient()

    # Create project with details
    project = client.create_project(
        name="Indicator Library",
        description="Professional technical indicators library",
        color="#10B981"
    )
    print(f"✓ Created project: {project['name']}")

    # Create sprint with specific dates
    start_date = date.today()
    end_date = start_date + timedelta(weeks=3)

    sprint = client.create_sprint(
        name="Alpha Release Sprint",
        project_id=project["id"],
        start_date=start_date,
        end_date=end_date,
        goal="Complete 5 core indicators with tests and documentation"
    )
    print(f"✓ Created sprint: {sprint['name']}")

    # Start the sprint
    sprint = client.start_sprint(sprint["id"])
    print(f"✓ Started sprint (status: {sprint['status']})")

    # Create detailed tasks with priorities and tags
    task1 = client.create_task(
        title="Implement RSI (Relative Strength Index)",
        description="14-period RSI with configurable overbought/oversold levels",
        project_id=project["id"],
        sprint_id=sprint["id"],
        priority="p1",
        tags=["indicator", "momentum", "core"],
        estimated_hours=8.0
    )
    print(f"✓ Created task: {task1['title']} (Priority: {task1['priority']})")

    task2 = client.create_task(
        title="Write unit tests for RSI",
        description="Comprehensive test coverage for RSI calculation",
        project_id=project["id"],
        sprint_id=sprint["id"],
        priority="p2",
        tags=["testing", "quality"],
        estimated_hours=4.0
    )
    print(f"✓ Created task: {task2['title']}")

    # Update task status
    task1_updated = client.update_task(task1["id"], status="in_progress")
    print(f"✓ Updated task status: {task1_updated['status']}")

    # Complete a task
    task1_completed = client.complete_task(task1["id"])
    print(f"✓ Completed task: {task1_completed['title']} (status: {task1_completed['status']})")

    # Get updated sprint stats
    stats = client.get_sprint_stats(sprint["id"])
    print(f"\nSprint Progress:")
    print(f"  Completion rate: {stats['completion_rate']}%")
    print(f"  Velocity: {stats['velocity']} tasks/day")


def example_3_batch_operations():
    """Example 3: Batch operations and analytics"""
    print("\n" + "="*60)
    print("Example 3: Batch Operations")
    print("="*60)

    client = SprintManagerClient()

    # Get or create project
    projects = client.list_projects()
    if projects:
        project = projects[0]
    else:
        project = client.create_project(name="Test Project")

    print(f"Using project: {project['name']}")

    # Batch create multiple tasks
    tasks_data = [
        {
            "title": f"Feature Task {i}",
            "description": f"Implement feature number {i}",
            "project_id": project["id"],
            "priority": "p2" if i <= 2 else "p3",
            "tags": ["feature", "batch-created"]
        }
        for i in range(1, 6)
    ]

    tasks = client.batch_create_tasks(tasks_data)
    print(f"✓ Batch created {len(tasks)} tasks")

    # Get overall statistics
    overall_stats = client.get_overall_stats()
    print(f"\nOverall Statistics:")
    print(f"  Total projects: {overall_stats['total_projects']}")
    print(f"  Total tasks: {overall_stats['total_tasks']}")
    print(f"  Completion rate: {overall_stats['completion_rate']}%")

    # Get tag statistics
    tag_stats = client.get_tag_stats()
    if tag_stats:
        print(f"\nTop Tags:")
        for tag in tag_stats[:5]:
            print(f"  {tag['tag']}: {tag['count']} tasks ({tag['completed']} completed)")


def example_4_sprint_management():
    """Example 4: Sprint lifecycle management"""
    print("\n" + "="*60)
    print("Example 4: Sprint Management")
    print("="*60)

    client = SprintManagerClient()

    # List all sprints
    all_sprints = client.list_sprints()
    print(f"Total sprints: {len(all_sprints)}")

    # Filter sprints by status
    active_sprints = client.list_sprints(status="active")
    print(f"Active sprints: {len(active_sprints)}")

    if active_sprints:
        sprint = active_sprints[0]
        print(f"\nActive Sprint: {sprint['name']}")

        # Get detailed stats
        stats = client.get_sprint_stats(sprint["id"])
        print(f"  Days remaining: {stats['days_remaining']}/{stats['total_days']}")
        print(f"  Tasks: {stats['completed_tasks']}/{stats['total_tasks']}")
        print(f"  Estimated hours: {stats['estimated_hours']}")
        print(f"  Actual hours: {stats['actual_hours']}")

        # List tasks in this sprint
        sprint_tasks = client.list_tasks(sprint_id=sprint["id"])
        print(f"\nTasks in sprint:")
        for task in sprint_tasks:
            print(f"  - [{task['status']}] {task['title']} ({task['priority']})")


def example_5_task_filtering():
    """Example 5: Advanced task filtering"""
    print("\n" + "="*60)
    print("Example 5: Task Filtering")
    print("="*60)

    client = SprintManagerClient()

    # Get all tasks
    all_tasks = client.list_tasks()
    print(f"Total tasks: {len(all_tasks)}")

    # Filter by status
    todo_tasks = client.list_tasks(status="todo")
    print(f"To Do tasks: {len(todo_tasks)}")

    in_progress_tasks = client.list_tasks(status="in_progress")
    print(f"In Progress tasks: {len(in_progress_tasks)}")

    done_tasks = client.list_tasks(status="done")
    print(f"Done tasks: {len(done_tasks)}")

    # Filter by priority
    p1_tasks = client.list_tasks(priority="p1")
    print(f"\nP1 (Critical) tasks: {len(p1_tasks)}")
    for task in p1_tasks:
        print(f"  - {task['title']} [{task['status']}]")

    # Filter backlog (tasks without sprint)
    backlog_tasks = client.list_tasks(sprint_id=0)
    print(f"\nBacklog tasks: {len(backlog_tasks)}")


def main():
    """Run all examples"""
    print("\n" + "="*60)
    print("Sprint Manager Pro - Python SDK Examples")
    print("="*60)
    print("\nMake sure the API is running at http://localhost:8000")
    print("Press Ctrl+C to exit at any time\n")

    try:
        # Run examples
        example_1_quick_start()
        example_2_detailed_workflow()
        example_3_batch_operations()
        example_4_sprint_management()
        example_5_task_filtering()

        print("\n" + "="*60)
        print("All examples completed successfully!")
        print("="*60)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure:")
        print("1. Backend API is running: python3 -m uvicorn main:app --reload")
        print("2. API is accessible at http://localhost:8000")


if __name__ == "__main__":
    main()
