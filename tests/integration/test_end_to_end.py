"""
End-to-end integration tests for the Todo App Core Functionality.
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.cli.todo_app import TodoApp
from src.services.task_service import TaskService


def test_end_to_end_functionality():
    """Test the complete workflow of the todo application."""
    # Create an app instance to test the full functionality
    app = TodoApp()
    service = app.task_service

    # Test adding multiple tasks
    task1 = service.add_task("Buy groceries")
    task2 = service.add_task("Walk the dog")
    task3 = service.add_task("Finish report")

    assert task1 is not None, "Task 1 should be added successfully"
    assert task2 is not None, "Task 2 should be added successfully"
    assert task3 is not None, "Task 3 should be added successfully"

    # Verify all tasks exist
    all_tasks = service.get_all_tasks()
    assert len(all_tasks) == 3, "Should have 3 tasks"

    # Test marking a task as complete
    success = service.mark_complete(task1.id)
    assert success == True, "Should be able to mark task as complete"

    # Verify the task is marked complete
    updated_task = service.get_task(task1.id)
    assert updated_task.completed == True, "Task should be marked as complete"

    # Test updating a task
    success = service.update_task(task2.id, "Walk the big dog")
    assert success == True, "Should be able to update task"

    # Verify the task was updated
    updated_task2 = service.get_task(task2.id)
    assert updated_task2.description == "Walk the big dog", "Task description should be updated"

    # Test deleting a task
    success = service.delete_task(task3.id)
    assert success == True, "Should be able to delete task"

    # Verify the task was deleted
    remaining_tasks = service.get_all_tasks()
    assert len(remaining_tasks) == 2, "Should have 2 tasks remaining"

    print("End-to-end test passed!")


def test_error_handling():
    """Test error handling for invalid operations."""
    app = TodoApp()
    service = app.task_service

    # Test adding empty task
    result = service.add_task("")
    assert result is None, "Should not add empty task"

    result = service.add_task("   ")  # Only whitespace
    assert result is None, "Should not add whitespace-only task"

    # Test operations on non-existent task
    success = service.delete_task(999)
    assert success == False, "Should not delete non-existent task"

    success = service.update_task(999, "New description")
    assert success == False, "Should not update non-existent task"

    success = service.mark_complete(999)
    assert success == False, "Should not mark non-existent task as complete"

    success = service.mark_incomplete(999)
    assert success == False, "Should not mark non-existent task as incomplete"

    task = service.get_task(999)
    assert task is None, "Should return None for non-existent task"

    print("Error handling test passed!")


if __name__ == "__main__":
    test_end_to_end_functionality()
    test_error_handling()
    print("All integration tests passed!")