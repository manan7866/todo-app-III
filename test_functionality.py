"""
Simple test to validate the todo app functionality
"""
import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from src.services.task_service import TaskService

def test_basic_functionality():
    # Create a task service instance
    service = TaskService()

    # Test adding a task
    task = service.add_task("Buy groceries")
    assert task is not None, "Task should be added successfully"
    assert task.description == "Buy groceries", "Task description should match"
    assert task.completed == False, "Task should be incomplete by default"

    # Test getting all tasks
    tasks = service.get_all_tasks()
    assert len(tasks) == 1, "Should have one task"
    assert tasks[0].description == "Buy groceries", "Task description should match"

    # Test marking as complete
    success = service.mark_complete(task.id)
    assert success == True, "Mark complete should succeed"

    # Verify the task is now complete
    updated_task = service.get_task(task.id)
    assert updated_task.completed == True, "Task should be marked as complete"

    # Test marking as incomplete
    success = service.mark_incomplete(task.id)
    assert success == True, "Mark incomplete should succeed"

    # Verify the task is now incomplete
    updated_task = service.get_task(task.id)
    assert updated_task.completed == False, "Task should be marked as incomplete"

    # Test updating task description
    success = service.update_task(task.id, "Buy food and supplies")
    assert success == True, "Update task should succeed"

    # Verify the task description is updated
    updated_task = service.get_task(task.id)
    assert updated_task.description == "Buy food and supplies", "Task description should be updated"

    # Test deleting task
    success = service.delete_task(task.id)
    assert success == True, "Delete task should succeed"

    # Verify task is deleted
    tasks = service.get_all_tasks()
    assert len(tasks) == 0, "Should have no tasks after deletion"

    print("All tests passed!")

if __name__ == "__main__":
    test_basic_functionality()