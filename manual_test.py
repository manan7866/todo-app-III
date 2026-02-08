#!/usr/bin/env python3
"""
Manual test to verify the todo app functionality with the new title/description feature.
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from cli.todo_app import TodoApp

def manual_test():
    """Manual test of the todo app functionality."""
    print("Manual testing of the updated todo app...")
    print("Creating TodoApp instance...")

    app = TodoApp()

    print("\nTesting add task functionality...")
    print("Adding task with title and description using quotes...")
    app.handle_add_task('add task "Buy groceries" "Milk, bread, eggs"')

    print("Adding task with just a title...")
    app.handle_add_task('add task "Complete project"')

    print("Adding task with simple format (splits at first space)...")
    app.handle_add_task('add task Write report for meeting')

    print("\nViewing all tasks...")
    app.handle_view_tasks()

    print("\nTesting update functionality...")
    print("Updating first task...")
    app.handle_update_task('update task 1 "Updated groceries" "Apples, bananas, oranges"')

    print("\nViewing tasks after update...")
    app.handle_view_tasks()

if __name__ == "__main__":
    manual_test()