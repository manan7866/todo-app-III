#!/usr/bin/env python3
"""
Test script to verify the todo app functionality with title and description.
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from cli.todo_app import TodoApp
from services.task_service import TaskService
from models.task import Task

def test_task_creation():
    """Test creating tasks with both title and description."""
    print("Testing task creation with title and description...")

    # Create a TaskService instance directly to test
    service = TaskService()

    # Test 1: Create a task with only title
    task1 = service.add_task("Buy groceries", "")
    print(f"Task 1: {task1}")
    assert task1.title == "Buy groceries"
    assert task1.description == ""
    print("PASS: Task with title only created successfully")

    # Test 2: Create a task with both title and description
    task2 = service.add_task("Complete project", "Finish the todo app implementation")
    print(f"Task 2: {task2}")
    assert task2.title == "Complete project"
    assert task2.description == "Finish the todo app implementation"
    print("PASS: Task with both title and description created successfully")

    # Test 3: Update task title and description
    update_success = service.update_task(task1.id, "Updated title", "Added description")
    print(f"Update success: {update_success}")
    assert update_success
    updated_task = service.get_task(task1.id)
    assert updated_task.title == "Updated title"
    assert updated_task.description == "Added description"
    print("PASS: Task update with both title and description works")

    # Test 4: Update only title
    update_success = service.update_task(task2.id, "New Title", None)
    assert update_success
    updated_task2 = service.get_task(task2.id)
    assert updated_task2.title == "New Title"
    assert updated_task2.description == "Finish the todo app implementation"  # Should remain unchanged
    print("PASS: Task title update (without description change) works")

    # Test 5: Update only description
    update_success = service.update_task(task2.id, None, "Updated description")
    assert update_success
    updated_task2 = service.get_task(task2.id)
    assert updated_task2.title == "New Title"  # Should remain unchanged
    assert updated_task2.description == "Updated description"
    print("PASS: Task description update (without title change) works")

    print("\nAll tests passed!")

def test_cli_parsing():
    """Test the CLI parsing function."""
    print("\nTesting CLI parsing functionality...")

    app = TodoApp()

    # Test parsing with quotes
    title, desc = app._parse_title_description('"Buy groceries" "Milk, bread, eggs"')
    assert title == "Buy groceries"
    assert desc == "Milk, bread, eggs"
    print("PASS: Quoted title and description parsing works")

    # Test parsing without quotes (splits at first space)
    title, desc = app._parse_title_description("Buy groceries milk and bread")
    # Current behavior: splits at first space, so title="Buy", description="groceries milk and bread"
    assert title == "Buy"
    assert desc == "groceries milk and bread"
    print("PASS: Unquoted title and description parsing works (splits at first space)")

    # Test parsing with two words (splits at first space)
    title, desc = app._parse_title_description("Simple task")
    # Current behavior: splits at first space, so title="Simple", description="task"
    assert title == "Simple"
    assert desc == "task"
    print("PASS: Two-word parsing works (splits at first space)")

    # Test parsing with quoted title only
    title, desc = app._parse_title_description('"Task with quotes"')
    assert title == "Task with quotes"
    assert desc == ""
    print("PASS: Quoted title-only parsing works")

    print("\nAll CLI parsing tests passed!")

if __name__ == "__main__":
    print("Running todo app functionality tests...\n")

    test_task_creation()
    test_cli_parsing()

    print("\nAll functionality tests completed successfully!")