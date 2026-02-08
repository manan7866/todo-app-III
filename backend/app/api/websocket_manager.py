from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List
import json
from uuid import UUID

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)

    def disconnect(self, websocket: WebSocket, user_id: str):
        if user_id in self.active_connections:
            self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def broadcast_to_user(self, message: dict, user_id: str):
        if user_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_text(json.dumps(message))
                except:
                    disconnected.append(connection)

            # Clean up disconnected connections
            for connection in disconnected:
                if user_id in self.active_connections:
                    try:
                        self.active_connections[user_id].remove(connection)
                        if not self.active_connections[user_id]:
                            del self.active_connections[user_id]
                    except ValueError:
                        pass  # Connection already removed


manager = ConnectionManager()