"""
Contract tests for the Todo App command interface.
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.cli.todo_app import TodoApp


def test_command_contract_add_task():
    """Test the 'add task' command contract."""
    app = TodoApp()
    service = app.task_service

    # Test adding a task
    initial_count = len(service.get_all_tasks())

    # Simulate the command processing
    app.handle_add_task("add task Buy groceries")

    tasks = service.get_all_tasks()
    assert len(tasks) == initial_count + 1
    assert tasks[-1].description == "Buy groceries"
    assert tasks[-1].completed == False


def test_command_contract_view_tasks():
    """Test the 'view tasks' command contract."""
    app = TodoApp()
    service = app.task_service

    # Add a task first
    service.add_task("Test task")

    # The view functionality is tested through the service directly
    tasks = service.get_all_tasks()
    assert len(tasks) == 1
    assert tasks[0].description == "Test task"


def test_command_contract_delete_task():
    """Test the 'delete task' command contract."""
    app = TodoApp()
    service = app.task_service

    # Add a task
    task = service.add_task("Task to delete")
    assert task is not None

    initial_count = len(service.get_all_tasks())

    # Delete the task
    app.handle_delete_task(f"delete task {task.id}")

    tasks = service.get_all_tasks()
    assert len(tasks) == initial_count - 1


def test_command_contract_update_task():
    """Test the 'update task' command contract."""
    app = TodoApp()
    service = app.task_service

    # Add a task
    task = service.add_task("Original task")
    assert task is not None

    # Update the task
    app.handle_update_task(f"update task {task.id} Updated task")

    updated_task = service.get_task(task.id)
    assert updated_task is not None
    assert updated_task.description == "Updated task"


def test_command_contract_mark_complete():
    """Test the 'mark complete' command contract."""
    app = TodoApp()
    service = app.task_service

    # Add a task
    task = service.add_task("Task to complete")
    assert task is not None
    assert task.completed == False

    # Mark as complete
    app.handle_mark_task(f"mark complete {task.id}")

    updated_task = service.get_task(task.id)
    assert updated_task is not None
    assert updated_task.completed == True


def test_command_contract_mark_incomplete():
    """Test the 'mark incomplete' command contract."""
    app = TodoApp()
    service = app.task_service

    # Add and complete a task
    task = service.add_task("Task to mark incomplete")
    service.mark_complete(task.id)
    assert service.get_task(task.id).completed == True

    # Mark as incomplete
    app.handle_mark_task(f"mark incomplete {task.id}")

    updated_task = service.get_task(task.id)
    assert updated_task is not None
    assert updated_task.completed == False


def test_command_error_handling():
    """Test command error handling contracts."""
    app = TodoApp()
    service = app.task_service

    # Test invalid task ID for delete
    result = app.handle_delete_task("delete task 999")
    # This should handle the error gracefully without crashing

    # Test invalid task ID for update
    result = app.handle_update_task("update task 999 new description")
    # This should handle the error gracefully without crashing

    # Test invalid task ID for mark complete
    result = app.handle_mark_task("mark complete 999")
    # This should handle the error gracefully without crashing

    # Test invalid task ID for mark incomplete
    result = app.handle_mark_task("mark incomplete 999")
    # This should handle the error gracefully without crashing

    # Test empty description for add
    initial_count = len(service.get_all_tasks())
    app.handle_add_task("add task ")
    final_count = len(service.get_all_tasks())
    assert initial_count == final_count  # Should not add empty task


if __name__ == "__main__":
    test_command_contract_add_task()
    test_command_contract_view_tasks()
    test_command_contract_delete_task()
    test_command_contract_update_task()
    test_command_contract_mark_complete()
    test_command_contract_mark_incomplete()
    test_command_error_handling()
    print("All command contract tests passed!")