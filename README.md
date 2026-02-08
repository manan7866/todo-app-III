# Todo App Core Functionality

A console-based todo application that allows users to manage tasks with add, view, delete, update, and mark complete/incomplete functionality.

## Features

- Add new tasks with descriptions
- View all tasks with completion status
- Delete tasks by ID
- Update task descriptions
- Mark tasks as complete/incomplete
- Console-based interface

## Usage

### Running the Application

```bash
python -m src
```

### Available Commands

- `add task <description>` - Add a new task
- `view tasks` - View all tasks
- `delete task <id>` - Delete a task by ID
- `update task <id> <new_description>` - Update a task description
- `mark complete <id>` - Mark a task as complete
- `mark incomplete <id>` - Mark a task as incomplete
- `help` - Show available commands
- `quit` or `exit` - Exit the application

### Example Usage

```
> add task Buy groceries
Task added successfully.

> add task Complete project
Task added successfully.

> view tasks
1. Buy groceries [Incomplete]
2. Complete project [Incomplete]

> mark complete 1
Task 1 marked as complete.

> view tasks
1. Buy groceries [Complete]
2. Complete project [Incomplete]

> quit
```

## Project Structure

```
src/
├── models/
│   └── task.py          # Task and TaskList classes
├── services/
│   └── task_service.py  # Business logic for task operations
├── cli/
│   └── todo_app.py      # Command-line interface
└── __main__.py          # Application entry point

tests/
├── unit/
├── contract/
└── integration/
```

## Development

- Source code located in `src/` directory
- Tests located in `tests/` directory
- Run tests: `python -m pytest tests/`