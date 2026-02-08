import json
from typing import Dict, Any, List
from pydantic import BaseModel
from ..models.todo import Todo
from ..database.session import Session, get_session
from sqlmodel import select
import uuid


class TaskOperationResult(BaseModel):
    """Result of a task operation"""
    success: bool
    message: str
    data: Any = None


class MCPServer:
    """
    MCP (Model Context Protocol) server that exposes task operations as tools
    for the AI agent to call.
    """

    def __init__(self, db_session: Session):
        self.db_session = db_session

    def create_task_tool(self, title: str, description: str = "", user_id: str = None) -> Dict[str, Any]:
        """
        Tool to create a new task.

        Args:
            title: Title of the task
            description: Description of the task
            user_id: ID of the user who owns the task

        Returns:
            Result of the operation
        """
        try:
            # Use the user_id from the current session if not provided
            effective_user_id = user_id or getattr(self, '_current_user_id', None)
            user_uuid = uuid.UUID(effective_user_id) if effective_user_id else None

            # Create a new task
            new_task = Todo(
                title=title,
                description=description,
                is_completed=False,
                user_id=user_uuid
            )

            self.db_session.add(new_task)
            self.db_session.commit()
            self.db_session.refresh(new_task)

            return TaskOperationResult(
                success=True,
                message=f"Task '{title}' created successfully",
                data={
                    "id": str(new_task.id),
                    "title": new_task.title,
                    "description": new_task.description,
                    "completed": new_task.is_completed
                }
            ).dict()
        except Exception as e:
            self.db_session.rollback()
            return TaskOperationResult(
                success=False,
                message=f"Failed to create task: {str(e)}",
                data=None
            ).dict()

    def list_tasks_tool(self, user_id: str) -> Dict[str, Any]:
        """
        Tool to list all tasks for a user.

        Args:
            user_id: ID of the user whose tasks to list

        Returns:
            List of tasks
        """
        try:
            user_uuid = uuid.UUID(user_id)

            # Query tasks for the user
            statement = select(Todo).where(Todo.user_id == user_uuid)
            tasks = self.db_session.exec(statement).all()

            task_list = []
            for task in tasks:
                task_list.append({
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.is_completed,
                    "created_at": task.created_at.isoformat() if task.created_at else None,
                    "updated_at": task.updated_at.isoformat() if task.updated_at else None
                })

            return TaskOperationResult(
                success=True,
                message=f"Found {len(task_list)} tasks for user",
                data=task_list
            ).dict()
        except Exception as e:
            return TaskOperationResult(
                success=False,
                message=f"Failed to list tasks: {str(e)}",
                data=None
            ).dict()

    def update_task_tool(self, task_id: str, title: str = None, description: str = None, completed: bool = None) -> Dict[str, Any]:
        """
        Tool to update an existing task.

        Args:
            task_id: ID of the task to update
            title: New title (optional)
            description: New description (optional)
            completed: New completion status (optional)

        Returns:
            Result of the operation
        """
        try:
            task_uuid = uuid.UUID(task_id)

            # Get the existing task
            task = self.db_session.get(Todo, task_uuid)
            if not task:
                return TaskOperationResult(
                    success=False,
                    message=f"Task with ID {task_id} not found",
                    data=None
                ).dict()

            # Update the task properties if provided
            if title is not None:
                task.title = title
            if description is not None:
                task.description = description
            if completed is not None:
                task.is_completed = completed

            self.db_session.add(task)
            self.db_session.commit()
            self.db_session.refresh(task)

            return TaskOperationResult(
                success=True,
                message=f"Task '{task.title}' updated successfully",
                data={
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.is_completed
                }
            ).dict()
        except Exception as e:
            self.db_session.rollback()
            return TaskOperationResult(
                success=False,
                message=f"Failed to update task: {str(e)}",
                data=None
            ).dict()

    def complete_task_tool(self, task_id: str) -> Dict[str, Any]:
        """
        Tool to mark a task as completed.

        Args:
            task_id: ID of the task to mark as completed

        Returns:
            Result of the operation
        """
        try:
            task_uuid = uuid.UUID(task_id)

            # Get the existing task
            task = self.db_session.get(Todo, task_uuid)
            if not task:
                return TaskOperationResult(
                    success=False,
                    message=f"Task with ID {task_id} not found",
                    data=None
                ).dict()

            # Mark as completed
            task.is_completed = True

            self.db_session.add(task)
            self.db_session.commit()
            self.db_session.refresh(task)

            return TaskOperationResult(
                success=True,
                message=f"Task '{task.title}' marked as completed",
                data={
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.is_completed
                }
            ).dict()
        except Exception as e:
            self.db_session.rollback()
            return TaskOperationResult(
                success=False,
                message=f"Failed to complete task: {str(e)}",
                data=None
            ).dict()

    def delete_task_tool(self, task_id: str) -> Dict[str, Any]:
        """
        Tool to delete a task.

        Args:
            task_id: ID of the task to delete

        Returns:
            Result of the operation
        """
        try:
            task_uuid = uuid.UUID(task_id)

            # Get the existing task
            task = self.db_session.get(Todo, task_uuid)
            if not task:
                return TaskOperationResult(
                    success=False,
                    message=f"Task with ID {task_id} not found",
                    data=None
                ).dict()

            # Delete the task
            self.db_session.delete(task)
            self.db_session.commit()

            return TaskOperationResult(
                success=True,
                message=f"Task '{task.title}' deleted successfully",
                data={"id": str(task.id)}
            ).dict()
        except Exception as e:
            self.db_session.rollback()
            return TaskOperationResult(
                success=False,
                message=f"Failed to delete task: {str(e)}",
                data=None
            ).dict()

    def get_tools_spec(self) -> List[Dict[str, Any]]:
        """
        Return the specification of available tools for the AI agent.
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": "create_task",
                    "description": "Create a new task for the user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {
                                "type": "string",
                                "description": "Title of the task"
                            },
                            "description": {
                                "type": "string",
                                "description": "Description of the task (optional)"
                            },
                            "user_id": {
                                "type": "string",
                                "description": "ID of the user who owns the task"
                            }
                        },
                        "required": ["title", "user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_tasks",
                    "description": "List all tasks for the user",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": {
                                "type": "string",
                                "description": "ID of the user whose tasks to list"
                            }
                        },
                        "required": ["user_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "update_task",
                    "description": "Update an existing task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {
                                "type": "string",
                                "description": "ID of the task to update"
                            },
                            "title": {
                                "type": "string",
                                "description": "New title for the task (optional)"
                            },
                            "description": {
                                "type": "string",
                                "description": "New description for the task (optional)"
                            },
                            "completed": {
                                "type": "boolean",
                                "description": "New completion status for the task (optional)"
                            }
                        },
                        "required": ["task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "complete_task",
                    "description": "Mark a task as completed",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {
                                "type": "string",
                                "description": "ID of the task to mark as completed"
                            }
                        },
                        "required": ["task_id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_task",
                    "description": "Delete a task",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task_id": {
                                "type": "string",
                                "description": "ID of the task to delete"
                            }
                        },
                        "required": ["task_id"]
                    }
                }
            }
        ]