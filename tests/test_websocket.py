def test_connect_and_send_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        # системное сообщение о подключении
        joined = ws.receive_json()
        assert joined["type"] == "system"
        assert joined["event"] == "joined"

        ws.send_json({"type": "message", "text": "Всем привет"})
        msg = ws.receive_json()
        assert msg["type"] == "message"
        assert msg["room_id"] == "python"
        assert msg["username"] == "alice"
        assert msg["text"] == "Всем привет"


def test_two_clients_same_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws_a:
        ws_a.receive_json()  # alice joined
        with client.websocket_connect("/ws/rooms/python?username=bob") as ws_b:
            ws_a.receive_json()  # bob joined (broadcast to alice)
            ws_b.receive_json()  # bob joined (broadcast to bob)

            ws_a.send_json({"type": "message", "text": "hi"})
            msg_a = ws_a.receive_json()
            msg_b = ws_b.receive_json()
            assert msg_a == msg_b
            assert msg_a["text"] == "hi"


def test_clients_in_different_rooms_isolated(client):
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws_a:
        ws_a.receive_json()
        with client.websocket_connect("/ws/rooms/room2?username=bob") as ws_b:
            ws_b.receive_json()
            ws_a.send_json({"type": "message", "text": "secret"})
            msg_a = ws_a.receive_json()
            assert msg_a["text"] == "secret"
            # bob не должен получить сообщение из room1 — отправим свой и убедимся,
            # что первым приходит именно его сообщение
            ws_b.send_json({"type": "message", "text": "own"})
            msg_b = ws_b.receive_json()
            assert msg_b["text"] == "own"
            assert msg_b["room_id"] == "room2"


def test_too_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # joined
        ws.send_json({"type": "message", "text": "x" * 301})
        err = ws.receive_json()
        assert err["type"] == "error"
        assert err["detail"] == "Message is too long"


def test_empty_username_closed(client):
    import pytest
    from starlette.websockets import WebSocketDisconnect

    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/rooms/python?username=   ") as ws:
            ws.receive_json()


def test_user_removed_after_disconnect(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        resp = client.get("/rooms/python/users")
        assert "alice" in resp.json()["users"]

    resp = client.get("/rooms/python/users")
    assert "alice" not in resp.json()["users"]
