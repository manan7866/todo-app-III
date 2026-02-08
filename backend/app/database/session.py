from sqlmodel import create_engine, Session, SQLModel
from sqlalchemy.pool import StaticPool
from typing import Generator
import os
from dotenv import load_dotenv

# Import models to register them with SQLModel metadata
from ..models.todo import Todo
from ..models.user import User
from ..models.conversation import Conversation
from ..models.message import Message

load_dotenv()

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL")

# For local development, use SQLite if PostgreSQL is not available
if not DATABASE_URL or "neon.tech" in DATABASE_URL:
    # Check if we can connect to the PostgreSQL database, otherwise fallback to SQLite
    DATABASE_URL = "sqlite:///./todo_app.db"
    print("Using SQLite database for local development")
else:
    print(f"Using database: {DATABASE_URL}")


# Create engine
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    poolclass=StaticPool if DATABASE_URL.startswith("sqlite") else None,
)


def create_db_and_tables():
    """Create database tables"""
    # Create all tables defined in the models
    SQLModel.metadata.create_all(bind=engine)

    # For SQLite, if the todos table exists but doesn't have the user_id column, add it
    from sqlalchemy import inspect, text
    insp = inspect(engine)
    existing_tables = insp.get_table_names()

    if "todos" in existing_tables:
        columns = insp.get_columns("todos")
        column_names = [col['name'] for col in columns]

        if "user_id" not in column_names:
            # Add the user_id column to existing todos table
            # Since we made user_id optional, we can add it as TEXT type first
            with engine.connect() as conn:
                conn.execute(text("ALTER TABLE todos ADD COLUMN user_id TEXT"))
                conn.commit()


def get_session() -> Generator[Session, None, None]:
    """Get database session"""
    with Session(engine) as session:
        yield session