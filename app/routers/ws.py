from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.schemas import RoomUsers
from app.websocket_manager import room_manager

router = APIRouter(tags=["websocket"])

MAX_MESSAGE_LENGTH = 300


@router.get("/rooms/{room_id}/users", response_model=RoomUsers)
def get_room_users(room_id: str):
    return RoomUsers(room_id=room_id, users=room_manager.get_users(room_id))


@router.websocket("/ws/rooms/{room_id}")
async def websocket_room(websocket: WebSocket, room_id: str, username: str | None = None):
    if username is None or not username.strip():
        await websocket.close(code=1008)
        return

    await room_manager.connect(room_id, username, websocket)
    await room_manager.broadcast(
        room_id,
        {"type": "system", "room_id": room_id, "username": username, "event": "joined"},
    )

    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") == "message":
                text = data.get("text", "")
                if len(text) > MAX_MESSAGE_LENGTH:
                    await websocket.send_json(
                        {"type": "error", "detail": "Message is too long"}
                    )
                    continue
                await room_manager.broadcast(
                    room_id,
                    {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": text,
                    },
                )
    except WebSocketDisconnect:
        room_manager.disconnect(room_id, username, websocket)
        await room_manager.broadcast(
            room_id,
            {"type": "system", "room_id": room_id, "username": username, "event": "left"},
        )
