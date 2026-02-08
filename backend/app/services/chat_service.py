import asyncio
import logging
import httpx
import json
from typing import Optional, Dict, Any
import os
from dotenv import load_dotenv
from sqlmodel import Session, select
from uuid import UUID

from ..models.conversation import Conversation
from ..models.message import Message
from ..models.user import User
from ..database.session import get_session
from .mcp_server import MCPServer

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()


class ChatService:
    """
    Service class to handle chat interactions with the AI assistant.
    Manages conversation state, calls the AI model, and processes MCP tool calls.
    """

    def __init__(self, mcp_server: MCPServer):
        self.mcp_server = mcp_server
        self.openrouter_api_key = os.getenv("OPENROUTER_API_KEY")
        self.openrouter_url = "https://openrouter.ai/api/v1/chat/completions"

    async def process_message(self, user_id: str, user_message: str, conversation_id: Optional[str] = None) -> str:
        """
        Process a user message and return the AI assistant's response.

        Args:
            user_id: ID of the user sending the message
            user_message: The message from the user
            conversation_id: Optional conversation ID to continue an existing conversation

        Returns:
            The AI assistant's response message
        """
        logger.info(f"Processing message for user {user_id}. Conversation ID: {conversation_id}")

        try:
            # Get or create conversation
            conversation = await self._get_or_create_conversation(user_id, conversation_id)

            # Get conversation history
            messages = await self._get_conversation_history(conversation.id)

            # Prepare messages for the AI
            ai_messages = [
                {"role": "system", "content": f"You are a helpful assistant that manages tasks for user {user_id}. You can add, list, update, complete, and delete tasks using the provided tools. Always confirm actions with the user before performing them. The user_id parameter for all task operations should be '{user_id}'."}
            ]

            # Add historical messages
            for msg in messages:
                ai_messages.append({
                    "role": msg.role,
                    "content": msg.content
                })

            # Add the new user message
            ai_messages.append({
                "role": "user", "content": user_message
            })

            logger.info(f"Calling OpenRouter API for user {user_id} with {len(ai_messages)} messages")

            # Prepare the request payload for OpenRouter API
            payload = {
                "model": "xiaomi/mimo-v2-flash:free",
                "messages": ai_messages,
                "tools": self.mcp_server.get_tools_spec(),
                "tool_choice": "auto",
            }

            # Make the API call to OpenRouter
            headers = {
                "Authorization": f"Bearer {self.openrouter_api_key}",
                "Content-Type": "application/json"
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.openrouter_url,
                    headers=headers,
                    json=payload
                )

            if response.status_code != 200:
                logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
                return f"I encountered an error connecting to the AI service. Status: {response.status_code}"

            response_data = response.json()

            # Extract the response message
            choices = response_data.get('choices', [])
            if not choices:
                logger.error("No choices returned from OpenRouter API")
                return "I received an unexpected response from the AI service."

            response_message = choices[0].get('message', {})
            tool_calls = response_message.get('tool_calls', [])

            # Handle tool calls if any
            if tool_calls:
                logger.info(f"Processing {len(tool_calls)} tool calls for user {user_id}")

                # Execute tool calls
                tool_results = []
                for tool_call in tool_calls:
                    function_info = tool_call.get('function', {})
                    function_name = function_info.get('name', '')

                    # Safely parse function arguments
                    try:
                        function_args = json.loads(function_info.get('arguments', '{}'))
                    except json.JSONDecodeError:
                        logger.error(f"Could not parse function arguments: {function_info.get('arguments', '')}")
                        function_args = {}

                    logger.info(f"Executing tool call: {function_name} with args: {function_args}")

                    # Automatically inject user_id for task operations if not provided
                    if function_name in ["create_task", "list_tasks", "update_task", "complete_task", "delete_task"]:
                        if "user_id" not in function_args:
                            function_args["user_id"] = user_id

                    # Call the appropriate MCP tool based on function name
                    if function_name == "create_task":
                        result = self.mcp_server.create_task_tool(**function_args)
                    elif function_name == "list_tasks":
                        result = self.mcp_server.list_tasks_tool(**function_args)
                    elif function_name == "update_task":
                        result = self.mcp_server.update_task_tool(**function_args)
                    elif function_name == "complete_task":
                        result = self.mcp_server.complete_task_tool(**function_args)
                    elif function_name == "delete_task":
                        result = self.mcp_server.delete_task_tool(**function_args)
                    else:
                        result = {"success": False, "message": f"Unknown function: {function_name}"}

                    logger.info(f"Tool call result: {result}")

                    tool_results.append({
                        "tool_call_id": tool_call.get('id'),
                        "role": "tool",
                        "content": str(result)
                    })

                # Get final response after tool execution
                # Prepare a follow-up request with tool results
                follow_up_messages = ai_messages + [response_message] + tool_results

                follow_up_payload = {
                    "model": "xiaomi/mimo-v2-flash:free",
                    "messages": follow_up_messages,
                    "tools": self.mcp_server.get_tools_spec(),  # Include tools in follow-up for consistency
                    "tool_choice": "none",  # Don't call tools again in follow-up
                }

                follow_up_response = await client.post(
                    self.openrouter_url,
                    headers=headers,
                    json=follow_up_payload
                )

                if follow_up_response.status_code != 200:
                    logger.error(f"OpenRouter follow-up API error: {follow_up_response.status_code} - {follow_up_response.text}")
                    return f"I encountered an error getting the final response. Status: {follow_up_response.status_code}"

                follow_up_data = follow_up_response.json()
                follow_up_choices = follow_up_data.get('choices', [])

                if not follow_up_choices:
                    logger.error("No choices returned from OpenRouter follow-up API")
                    return "I received an unexpected response from the AI service."

                logger.info(f"Final response generated for user {user_id}")
                return follow_up_choices[0].get('message', {}).get('content', 'No response content')

            else:
                # No tool calls, return the content directly
                content = response_message.get('content', 'No response content')
                logger.info(f"No tool calls, returning direct response for user {user_id}")
                return content

        except Exception as e:
            logger.error(f"Error processing message for user {user_id}: {str(e)}")
            return f"I encountered an error processing your request: {str(e)}. Please try again."

    async def _get_or_create_conversation(self, user_id: str, conversation_id: Optional[str]) -> Conversation:
        """
        Get an existing conversation or create a new one.
        """
        with next(get_session()) as session:
            if conversation_id:
                # Try to get existing conversation
                try:
                    conv_uuid = UUID(conversation_id)
                    conversation = session.get(Conversation, conv_uuid)

                    if conversation and str(conversation.user_id) == user_id:
                        return conversation
                    else:
                        raise ValueError("Conversation not found or access denied")
                except ValueError:
                    # Invalid UUID, create new conversation
                    conversation = Conversation(user_id=UUID(user_id))
                    session.add(conversation)
                    session.commit()
                    session.refresh(conversation)
                    return conversation
            else:
                # Create new conversation
                conversation = Conversation(user_id=UUID(user_id))
                session.add(conversation)
                session.commit()
                session.refresh(conversation)
                return conversation

    async def _get_conversation_history(self, conversation_id: UUID) -> list[Message]:
        """
        Retrieve the message history for a conversation.
        """
        with next(get_session()) as session:
            messages = session.exec(
                select(Message)
                .where(Message.conversation_id == conversation_id)
                .order_by(Message.timestamp.asc())
            ).all()
            return messages