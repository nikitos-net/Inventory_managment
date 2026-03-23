from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends
from app.services.websocket_manager import websocket_manager
from app.auth.security import verify_token
from app.database import db
from app.models.user import User
import json
from app.auth.dependencies import require_admin


router = APIRouter()

@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...)
):
    await websocket.accept()
    token_data = verify_token(token)
    await websocket_manager.connect(websocket, token_data.user_id)
    db_session = db.get_session()
    user_id= token_data.user_id
    user = db_session.query(User).filter(User.id == user_id).first()
    await websocket.send_json({
        "type": "connection_established",
        "message": f"Connected as {user.email}",
        "user_id": user_id,
        "role": user.role
    })
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket, user_id)

        

@router.get("/connections", summary="Get active WebSocket connections")
async def get_connections(current_user = Depends(require_admin)):
    """
    Get information about active WebSocket connections (admin only)
    """
    connected_users = websocket_manager.get_connected_users()
    return {
        "active_connections": len(connected_users),
        "connected_users": connected_users
    }