#!/usr/bin/env python3
"""
Debug script to check the CLI parsing function.
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from cli.todo_app import TodoApp

def debug_parsing():
    """Debug the CLI parsing function."""
    app = TodoApp()

    print("Testing parsing function:")

    # Test parsing without quotes
    test_input = "Buy groceries milk and bread"
    title, desc = app._parse_title_description(test_input)
    print(f"Input: '{test_input}'")
    print(f"Title: '{title}'")
    print(f"Description: '{desc}'")
    print(f"Expected title: 'Buy groceries'")
    print(f"Expected description: 'milk and bread'")
    print()

    # Test parsing with quotes
    test_input2 = '"Buy groceries" "Milk, bread, eggs"'
    title2, desc2 = app._parse_title_description(test_input2)
    print(f"Input: '{test_input2}'")
    print(f"Title: '{title2}'")
    print(f"Description: '{desc2}'")
    print(f"Expected title: 'Buy groceries'")
    print(f"Expected description: 'Milk, bread, eggs'")
    print()

if __name__ == "__main__":
    debug_parsing()