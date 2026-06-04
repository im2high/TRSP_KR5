from fastapi import WebSocket


class RoomManager:
    """Управляет комнатами и подключениями WebSocket."""

    def __init__(self) -> None:
        # room_id -> { username -> [websocket, ...] }
        self._rooms: dict[str, dict[str, list[WebSocket]]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        room = self._rooms.setdefault(room_id, {})
        room.setdefault(username, []).append(websocket)

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        room = self._rooms.get(room_id)
        if not room:
            return
        sockets = room.get(username)
        if sockets and websocket in sockets:
            sockets.remove(websocket)
        if sockets is not None and not sockets:
            del room[username]
        if not room:
            del self._rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict) -> None:
        room = self._rooms.get(room_id, {})
        for sockets in list(room.values()):
            for ws in list(sockets):
                await ws.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return list(self._rooms.get(room_id, {}).keys())


room_manager = RoomManager()
