"""
Unit tests for TaskService.
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.services.task_service import TaskService


def test_task_service_add_task():
    """Test adding tasks via TaskService."""
    service = TaskService()

    # Add a task
    task = service.add_task("New task")
    assert task is not None
    assert task.id == 1
    assert task.description == "New task"
    assert task.completed == False

    # Verify task exists in service
    all_tasks = service.get_all_tasks()
    assert len(all_tasks) == 1
    assert all_tasks[0].id == 1

    # Test adding empty task
    empty_task = service.add_task("")
    assert empty_task is None

    # Test adding whitespace-only task
    whitespace_task = service.add_task("   ")
    assert whitespace_task is None


def test_task_service_get_all_tasks():
    """Test getting all tasks from TaskService."""
    service = TaskService()

    # Add multiple tasks
    service.add_task("Task 1")
    service.add_task("Task 2")
    service.add_task("Task 3")

    all_tasks = service.get_all_tasks()
    assert len(all_tasks) == 3
    assert all_tasks[0].id == 1
    assert all_tasks[1].id == 2
    assert all_tasks[2].id == 3


def test_task_service_delete_task():
    """Test deleting tasks via TaskService."""
    service = TaskService()

    # Add a task
    task = service.add_task("Task to delete")
    assert task is not None

    # Verify task exists
    assert service.get_task(task.id) is not None

    # Delete the task
    success = service.delete_task(task.id)
    assert success == True

    # Verify task is gone
    assert service.get_task(task.id) is None

    # Test deleting non-existent task
    success = service.delete_task(999)
    assert success == False


def test_task_service_update_task():
    """Test updating tasks via TaskService."""
    service = TaskService()

    # Add a task
    task = service.add_task("Original task")
    assert task is not None

    # Update task description
    success = service.update_task(task.id, "Updated task")
    assert success == True

    # Verify update
    updated_task = service.get_task(task.id)
    assert updated_task.description == "Updated task"

    # Test updating with empty description
    success = service.update_task(task.id, "")
    assert success == False

    # Test updating non-existent task
    success = service.update_task(999, "New task")
    assert success == False


def test_task_service_mark_complete_incomplete():
    """Test marking tasks as complete/incomplete via TaskService."""
    service = TaskService()

    # Add a task
    task = service.add_task("Test task")
    assert task is not None

    # Verify initial state
    assert service.get_task(task.id).completed == False

    # Mark as complete
    success = service.mark_complete(task.id)
    assert success == True

    # Verify marked complete
    assert service.get_task(task.id).completed == True

    # Mark as incomplete
    success = service.mark_incomplete(task.id)
    assert success == True

    # Verify marked incomplete
    assert service.get_task(task.id).completed == False

    # Test marking non-existent task
    success = service.mark_complete(999)
    assert success == False

    success = service.mark_incomplete(999)
    assert success == False


def test_task_service_get_task():
    """Test getting a specific task from TaskService."""
    service = TaskService()

    # Add a task
    task = service.add_task("Test task")
    assert task is not None

    # Get the task
    retrieved_task = service.get_task(task.id)
    assert retrieved_task is not None
    assert retrieved_task.id == task.id
    assert retrieved_task.description == task.description

    # Test getting non-existent task
    not_found = service.get_task(999)
    assert not_found is None


def test_acceptance_tests():
    """Test acceptance scenarios from the specification."""
    service = TaskService()

    # Acceptance test for add task scenario 1: Add task successfully
    task = service.add_task("Buy groceries")
    assert task is not None
    assert task.description == "Buy groceries"
    assert service.get_task(task.id) is not None

    # Acceptance test for add task scenario 2: Empty description should fail
    empty_task = service.add_task("")
    assert empty_task is None

    # Acceptance test for add task scenario 2: Whitespace-only description should fail
    whitespace_task = service.add_task("   ")
    assert whitespace_task is None

    # Acceptance test for view tasks: Multiple tasks
    service.add_task("Complete project")
    service.add_task("Send emails")
    all_tasks = service.get_all_tasks()
    assert len(all_tasks) == 3  # Including the first task

    # Acceptance test for view tasks: No tasks
    empty_service = TaskService()
    no_tasks = empty_service.get_all_tasks()
    assert len(no_tasks) == 0

    # Acceptance test for mark complete: Mark task as complete
    service.mark_complete(task.id)
    marked_task = service.get_task(task.id)
    assert marked_task.completed == True

    # Acceptance test for mark incomplete: Mark task as incomplete
    service.mark_incomplete(task.id)
    unmarked_task = service.get_task(task.id)
    assert unmarked_task.completed == False

    # Acceptance test for update task: Update task description
    success = service.update_task(task.id, "Buy food items")
    assert success == True
    updated_task = service.get_task(task.id)
    assert updated_task.description == "Buy food items"

    # Acceptance test for update non-existent task: Should fail
    update_success = service.update_task(999, "Non-existent task")
    assert update_success == False

    # Acceptance test for delete task: Delete task successfully
    delete_success = service.delete_task(task.id)
    assert delete_success == True
    deleted_task = service.get_task(task.id)
    assert deleted_task is None

    # Acceptance test for delete non-existent task: Should fail
    delete_non_existent = service.delete_task(999)
    assert delete_non_existent == False


if __name__ == "__main__":
    test_task_service_add_task()
    test_task_service_get_all_tasks()
    test_task_service_delete_task()
    test_task_service_update_task()
    test_task_service_mark_complete_incomplete()
    test_task_service_get_task()
    test_acceptance_tests()
    print("All TaskService unit tests passed!")