from fastapi import APIRouter, Depends, HTTPException, status, Request, WebSocket
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
import jwt
from datetime import datetime
import os
from dotenv import load_dotenv
from sqlmodel import Session, select
from uuid import UUID
from slowapi import Limiter
from slowapi.util import get_remote_address
import sys
import asyncio
from pathlib import Path

from ..database.session import get_session
from ..models.conversation import Conversation
from ..models.message import Message
from ..models.user import User

# Add the agents-sdk to the path to access the agents
agents_sdk_path = Path(__file__).parent.parent.parent / "agents-sdk"
sys.path.insert(0, str(agents_sdk_path))  # Insert at the beginning to prioritize

# Import agents components
from agents import Runner, SQLiteSession

# Global variables to hold agent instances (loaded lazily)
_triage_agent = None
_config = None

def get_agents():
    """Lazy load agents when first needed to avoid startup issues"""
    global _triage_agent, _config

    if _triage_agent is None or _config is None:
        # Add the agents-sdk to the path to access the agents
        agents_sdk_path = Path(__file__).parent.parent.parent / "agents-sdk"
        import sys
        original_path = sys.path[:]
        try:
            sys.path.insert(0, str(agents_sdk_path))

            # Import the agents using importlib since directory name has hyphen
            import importlib.util
            agents_sdk_path = Path(__file__).parent.parent.parent / "agents-sdk"

            # Load main module
            main_spec = importlib.util.spec_from_file_location("agents_main", str(agents_sdk_path / "main.py"))
            main_module = importlib.util.module_from_spec(main_spec)
            main_spec.loader.exec_module(main_module)
            triage_agent = main_module.triage_agent

            # Load config module
            config_spec = importlib.util.spec_from_file_location("agents_config", str(agents_sdk_path / "connection.py"))
            config_module = importlib.util.module_from_spec(config_spec)
            config_spec.loader.exec_module(config_module)
            config = config_module.config

            _triage_agent = triage_agent
            _config = config
        finally:
            sys.path[:] = original_path  # Restore original path

    return _triage_agent, _config

# Load environment variables
load_dotenv()

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)

# Initialize router
router = APIRouter(prefix="/api", tags=["chat"])

# Security scheme for JWT
security = HTTPBearer()

# Get JWT secret from environment
JWT_SECRET = os.getenv("JWT_SECRET")


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    conversation_id: str
    message: str
    timestamp: datetime


def verify_jwt_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """
    Verify JWT token and return decoded payload.
    This function acts as a dependency for routes that require authentication.
    """
    token = credentials.credentials

    try:
        # Decode the JWT token
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_user_from_token(payload: dict = Depends(verify_jwt_token), session: Session = Depends(get_session)) -> User:
    """
    Extract user information from JWT payload and verify user exists in database.
    """
    user_id = payload.get("sub")  # Use "sub" field as user_id (standard JWT claim)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload: missing user_id",
        )

    try:
        user_uuid = UUID(user_id)
        user = session.get(User, user_uuid)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )

        return user
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID format",
        )


@router.post("/{user_id}/chat", response_model=ChatResponse)
@limiter.limit("10/minute")  # Allow 10 requests per minute per IP
async def chat_endpoint(
    request: Request,
    user_id: str,
    chat_request: ChatRequest,
    current_user: User = Depends(get_user_from_token),
    session: Session = Depends(get_session)
):
    """
    Main chat endpoint that handles conversation with the AI assistant.
    Authenticates the user via JWT, loads conversation history, processes the message
    with the OpenAI agents, and stores the interaction in the database.
    """
    # Verify that the user_id in the path matches the authenticated user
    if current_user.id != UUID(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: user ID mismatch"
        )

    try:
        # Safely try to use agents, with fallback to simple responses
        import asyncio
        response_message = ""

        try:
            # Get agents (lazy loaded)
            triage_agent, config = get_agents()

            # Create a temporary session for the agent
            agent_session = SQLiteSession(f"user_{user_id}_conversation_{chat_request.conversation_id or 'new'}")

            # Prepare the message with user context for the agent
            full_message = f"{chat_request.message} (Context: user_id={user_id})"

            async def run_agent():
                try:
                    result = Runner.run_streamed(
                        triage_agent,
                        full_message,
                        run_config=config,
                        session=agent_session
                    )

                    # Collect the response from the agent
                    response_parts = []

                    async for event in result.stream_events():
                        if event.type == "raw_response_event":
                            # Process the response based on the event data type
                            if hasattr(event.data, 'delta'):
                                response_parts.append(event.data.delta)
                            elif hasattr(event.data, 'content'):
                                response_parts.append(event.data.content)
                            elif isinstance(event.data, dict) and 'content' in event.data:
                                response_parts.append(event.data['content'])
                            elif str(event.data).strip():
                                response_parts.append(str(event.data))

                    return "".join(response_parts) if response_parts else "I processed your request."
                except Exception as e:
                    print(f"Agent execution error: {str(e)}")  # Log the error for debugging
                    return f"An error occurred while processing your request: {str(e)}"

            response_message = await asyncio.wait_for(run_agent(), timeout=30.0)  # Reduced timeout to prevent hanging
        except Exception as e:
            # If agents fail completely, provide a simple response indicating the issue
            print(f"Agents system error: {str(e)}")
            # Try to parse the request simply to handle basic task operations
            message_lower = chat_request.message.lower()

            if "complete" in message_lower or "finish" in message_lower or "done" in message_lower:
                response_message = "I understand you want to complete a task. The AI agents are currently experiencing issues. Please use the main interface to manage your tasks directly."
            elif "create" in message_lower or "add" in message_lower:
                response_message = "I understand you want to create a task. The AI agents are currently experiencing issues. Please use the main interface to manage your tasks directly."
            elif "delete" in message_lower or "remove" in message_lower:
                response_message = "I understand you want to delete a task. The AI agents are currently experiencing issues. Please use the main interface to manage your tasks directly."
            else:
                response_message = "The AI assistant is currently experiencing technical difficulties. Please try again later or use the main interface to manage your tasks."

        # Create or retrieve conversation
        if chat_request.conversation_id:
            try:
                conversation_uuid = UUID(chat_request.conversation_id)
                conversation = session.get(Conversation, conversation_uuid)

                if not conversation or str(conversation.user_id) != user_id:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Conversation not found or access denied"
                    )
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid conversation ID format"
                )
        else:
            # Create a new conversation
            conversation = Conversation(user_id=UUID(user_id))
            session.add(conversation)
            session.commit()
            session.refresh(conversation)

        # Save user message to conversation
        user_message = Message(
            conversation_id=conversation.id,
            role="user",
            content=chat_request.message
        )
        session.add(user_message)

        # Save assistant message to conversation
        assistant_message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=response_message
        )
        session.add(assistant_message)

        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        session.add(conversation)

        session.commit()

        return ChatResponse(
            conversation_id=str(conversation.id),
            message=response_message,
            timestamp=datetime.utcnow()
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing chat request with agents: {str(e)}"
        )



@router.get("/{user_id}/conversations", dependencies=[Depends(verify_jwt_token)])
@limiter.limit("20/minute")  # Allow 20 requests per minute per IP
async def list_user_conversations(
    request: Request,
    user_id: str,
    current_user: User = Depends(get_user_from_token),
    session: Session = Depends(get_session)
):
    """
    Retrieve all conversations for the authenticated user.
    """
    # Verify that the user_id in the path matches the authenticated user
    if current_user.id != UUID(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: user ID mismatch"
        )

    try:
        conversations = session.exec(
            select(Conversation)
            .where(Conversation.user_id == current_user.id)
            .order_by(Conversation.updated_at.desc())
        ).all()

        return [
            {
                "id": str(conv.id),
                "title": conv.title,
                "created_at": conv.created_at,
                "updated_at": conv.updated_at
            }
            for conv in conversations
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving conversations: {str(e)}"
        )


@router.get("/{user_id}/conversations/{conversation_id}", dependencies=[Depends(verify_jwt_token)])
@limiter.limit("20/minute")  # Allow 20 requests per minute per IP
async def get_conversation_history(
    request: Request,
    user_id: str,
    conversation_id: str,
    current_user: User = Depends(get_user_from_token),
    session: Session = Depends(get_session)
):
    """
    Retrieve message history for a specific conversation.
    """
    # Verify that the user_id in the path matches the authenticated user
    if current_user.id != UUID(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: user ID mismatch"
        )

    try:
        conversation_uuid = UUID(conversation_id)
        conversation = session.get(Conversation, conversation_uuid)

        if not conversation or conversation.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found or access denied"
            )

        messages = session.exec(
            select(Message)
            .where(Message.conversation_id == conversation_uuid)
            .order_by(Message.timestamp.asc())
        ).all()

        return {
            "conversation_id": str(conversation.id),
            "title": conversation.title,
            "messages": [
                {
                    "id": str(msg.id),
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp
                }
                for msg in messages
            ]
        }
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid conversation ID format"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving conversation history: {str(e)}"
        )