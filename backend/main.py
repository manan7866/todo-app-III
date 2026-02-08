from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from contextlib import asynccontextmanager
from sqlmodel import SQLModel
from app.database.session import engine, create_db_and_tables
from app.api.todo_routes import router as todo_router
from app.api.auth_routes import router as auth_router
from app.api.chat_routes import router as chat_router
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables on startup
    create_db_and_tables()
    yield
    # Cleanup on shutdown if needed


def create_app():
    app = FastAPI(title="Todo API", version="1.0.0", lifespan=lifespan)

    # Add rate limiting middleware
    app.state.limiter = Limiter(key_func=get_remote_address)
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, specify your frontend URL
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    app.include_router(todo_router)
    app.include_router(auth_router)
    app.include_router(chat_router)

    # Add WebSocket endpoint directly to the app
    @app.websocket("/ws/{user_id}")
    async def websocket_endpoint(websocket: WebSocket, user_id: str):
        """WebSocket endpoint for real-time updates"""
        from app.api.websocket_manager import manager as websocket_manager
        await websocket_manager.connect(websocket, user_id)
        try:
            while True:
                # Just keep the connection alive
                # Receive text but don't process it for now
                data = await websocket.receive_text()
        except WebSocketDisconnect:
            websocket_manager.disconnect(websocket, user_id)

    @app.get("/")
    def read_root():
        return {"message": "Todo API is running!"}

    @app.get("/health")
    def health_check():
        return {"status": "healthy"}

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
