from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from ..database.session import get_session
from ..models.todo import Todo, TodoCreate, TodoUpdate, TodoResponse
from ..models.user import User
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
import os
import uuid

# JWT Configuration
JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> User:
    """Get current user from JWT token"""
    try:
        import uuid
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            raise HTTPException(
                status_code=401,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Convert string to UUID
        user_id = uuid.UUID(user_id_str)
    except (jwt.PyJWTError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


router = APIRouter(prefix="/api/v1/todos", tags=["todos"])


@router.post("/", response_model=TodoResponse)
def create_todo(todo: TodoCreate, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)) -> TodoResponse:
    """Create a new todo item"""
    # Create the todo with the current user's ID
    db_todo = Todo(
        **todo.model_dump(),
        user_id=current_user.id
    )
    session.add(db_todo)
    session.commit()
    session.refresh(db_todo)
    return TodoResponse.model_validate(db_todo)


@router.get("/", response_model=List[TodoResponse])
def read_todos(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> List[TodoResponse]:
    """Get current user's todo items with optional pagination"""
    statement = select(Todo).where(Todo.user_id == current_user.id).offset(skip).limit(limit)
    todos = session.exec(statement).all()
    return [TodoResponse.model_validate(todo) for todo in todos]


@router.get("/{todo_id}", response_model=TodoResponse)
def read_todo(todo_id: str, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)) -> TodoResponse:
    """Get a specific todo item by ID"""
    import uuid
    try:
        # Convert the string ID to UUID
        uuid_id = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid todo ID format")

    todo = session.get(Todo, uuid_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    # Check if the todo belongs to the current user
    if todo.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied: You can only access your own tasks")

    return TodoResponse.model_validate(todo)


@router.put("/{todo_id}", response_model=TodoResponse)
def update_todo(
    todo_id: str,
    todo_update: TodoUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> TodoResponse:
    """Update a specific todo item"""
    import uuid
    try:
        # Convert the string ID to UUID
        uuid_id = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid todo ID format")

    db_todo = session.get(Todo, uuid_id)
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    # Check if the todo belongs to the current user
    if db_todo.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied: You can only update your own tasks")

    # Update the todo with provided values
    update_data = todo_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_todo, field, value)

    session.add(db_todo)
    session.commit()
    session.refresh(db_todo)
    return TodoResponse.model_validate(db_todo)


@router.delete("/{todo_id}")
def delete_todo(todo_id: str, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    """Delete a specific todo item"""
    import uuid
    try:
        # Convert the string ID to UUID
        uuid_id = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid todo ID format")

    todo = session.get(Todo, uuid_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    # Check if the todo belongs to the current user
    if todo.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied: You can only delete your own tasks")

    session.delete(todo)
    session.commit()
    return {"message": "Todo deleted successfully"}


@router.patch("/{todo_id}/toggle", response_model=TodoResponse)
def toggle_todo_completion(todo_id: str, current_user: User = Depends(get_current_user), session: Session = Depends(get_session)) -> TodoResponse:
    """Toggle the completion status of a todo item"""
    import uuid
    try:
        # Convert the string ID to UUID
        uuid_id = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid todo ID format")

    todo = session.get(Todo, uuid_id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    # Check if the todo belongs to the current user
    if todo.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied: You can only toggle your own tasks")

    todo.is_completed = not todo.is_completed
    session.add(todo)
    session.commit()
    session.refresh(todo)
    return TodoResponse.model_validate(todo)