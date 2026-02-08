"""
Unit tests for Task and TaskList models.
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.models.task import Task, TaskList


def test_task_creation():
    """Test basic Task creation."""
    task = Task(1, "Test task", False)

    assert task.id == 1
    assert task.description == "Test task"
    assert task.completed == False
    assert task.created_at is not None


def test_task_string_representation():
    """Test Task string representation."""
    task = Task(1, "Test task", False)
    expected = "1. Test task [Incomplete]"
    assert str(task) == expected

    task.completed = True
    expected = "1. Test task [Complete]"
    assert str(task) == expected


def test_task_to_dict():
    """Test Task to dictionary conversion."""
    task = Task(1, "Test task", True)
    task_dict = task.to_dict()

    assert task_dict["id"] == 1
    assert task_dict["description"] == "Test task"
    assert task_dict["completed"] == True
    assert "created_at" in task_dict


def test_task_list_add_task():
    """Test adding tasks to TaskList."""
    task_list = TaskList()

    task = task_list.add_task("First task")
    assert task.id == 1
    assert task.description == "First task"
    assert task.completed == False

    task2 = task_list.add_task("Second task")
    assert task2.id == 2
    assert task2.description == "Second task"


def test_task_list_get_task():
    """Test getting tasks by ID from TaskList."""
    task_list = TaskList()

    task = task_list.add_task("Test task")
    retrieved = task_list.get_task(task.id)

    assert retrieved is not None
    assert retrieved.id == task.id
    assert retrieved.description == task.description

    # Test getting non-existent task
    not_found = task_list.get_task(999)
    assert not_found is None


def test_task_list_get_all_tasks():
    """Test getting all tasks from TaskList."""
    task_list = TaskList()

    task1 = task_list.add_task("First task")
    task2 = task_list.add_task("Second task")

    all_tasks = task_list.get_all_tasks()
    assert len(all_tasks) == 2
    assert all_tasks[0].id == 1
    assert all_tasks[1].id == 2


def test_task_list_update_task():
    """Test updating tasks in TaskList."""
    task_list = TaskList()

    task = task_list.add_task("Original task")

    # Update description
    success = task_list.update_task(task.id, "Updated task")
    assert success == True

    updated_task = task_list.get_task(task.id)
    assert updated_task.description == "Updated task"

    # Update completion status
    success = task_list.update_task(task.id, completed=True)
    assert success == True

    updated_task = task_list.get_task(task.id)
    assert updated_task.completed == True

    # Update both description and completion
    success = task_list.update_task(task.id, "Final task", completed=False)
    assert success == True

    updated_task = task_list.get_task(task.id)
    assert updated_task.description == "Final task"
    assert updated_task.completed == False

    # Test updating non-existent task
    success = task_list.update_task(999, "Non-existent task")
    assert success == False


def test_task_list_delete_task():
    """Test deleting tasks from TaskList."""
    task_list = TaskList()

    task = task_list.add_task("Task to delete")

    # Verify task exists
    assert task_list.get_task(task.id) is not None

    # Delete the task
    success = task_list.delete_task(task.id)
    assert success == True

    # Verify task is gone
    assert task_list.get_task(task.id) is None

    # Test deleting non-existent task
    success = task_list.delete_task(999)
    assert success == False


def test_task_list_mark_complete_incomplete():
    """Test marking tasks as complete/incomplete."""
    task_list = TaskList()

    task = task_list.add_task("Test task")

    # Mark as complete
    success = task_list.mark_complete(task.id)
    assert success == True

    marked_task = task_list.get_task(task.id)
    assert marked_task.completed == True

    # Mark as incomplete
    success = task_list.mark_incomplete(task.id)
    assert success == True

    marked_task = task_list.get_task(task.id)
    assert marked_task.completed == False


def test_task_list_clear_completed():
    """Test clearing completed tasks."""
    task_list = TaskList()

    task1 = task_list.add_task("Task 1")
    task2 = task_list.add_task("Task 2")
    task3 = task_list.add_task("Task 3")

    # Mark some tasks as complete
    task_list.mark_complete(task2.id)
    task_list.mark_complete(task3.id)

    # Verify we have 3 tasks
    assert len(task_list.get_all_tasks()) == 3

    # Clear completed tasks
    removed_count = task_list.clear_completed()
    assert removed_count == 2

    # Verify only the incomplete task remains
    remaining_tasks = task_list.get_all_tasks()
    assert len(remaining_tasks) == 1
    assert remaining_tasks[0].id == task1.id


if __name__ == "__main__":
    test_task_creation()
    test_task_string_representation()
    test_task_to_dict()
    test_task_list_add_task()
    test_task_list_get_task()
    test_task_list_get_all_tasks()
    test_task_list_update_task()
    test_task_list_delete_task()
    test_task_list_mark_complete_incomplete()
    test_task_list_clear_completed()
    print("All Task and TaskList unit tests passed!")