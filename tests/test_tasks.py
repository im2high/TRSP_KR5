from tests.conftest import OTHER_USER, USER


def _create_task(client, headers=USER, **overrides):
    payload = {
        "title": "Подготовить тесты",
        "description": "Написать интеграционные тесты",
        "status": "todo",
        "priority": 4,
    }
    payload.update(overrides)
    return client.post("/tasks", json=payload, headers=headers)


def test_create_task_success(client):
    resp = _create_task(client)
    assert resp.status_code == 201
    data = resp.json()
    assert data["id"] == 1
    assert data["title"] == "Подготовить тесты"
    assert data["owner_id"] == 10


def test_create_task_short_title_422(client):
    resp = _create_task(client, title="ab")
    assert resp.status_code == 422


def test_create_task_without_user_header_401(client):
    resp = client.post(
        "/tasks",
        json={"title": "Test task", "priority": 1},
        headers={},
    )
    assert resp.status_code == 401


def test_user_sees_only_own_tasks(client):
    _create_task(client, headers=USER, title="Task of user 10")
    _create_task(client, headers=OTHER_USER, title="Task of user 20")

    resp = client.get("/tasks", headers=USER)
    assert resp.status_code == 200
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["owner_id"] == 10


def test_filter_by_status_and_min_priority(client):
    _create_task(client, title="Low todo", status="todo", priority=1)
    _create_task(client, title="High todo", status="todo", priority=5)
    _create_task(client, title="Done task", status="done", priority=5)

    resp = client.get("/tasks?status=todo&min_priority=3", headers=USER)
    assert resp.status_code == 200
    tasks = resp.json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "High todo"


def test_update_status_success(client):
    task_id = _create_task(client).json()["id"]
    resp = client.patch(
        f"/tasks/{task_id}/status", json={"status": "done"}, headers=USER
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"


def test_get_foreign_or_missing_task_404(client):
    task_id = _create_task(client, headers=USER).json()["id"]
    # чужой пользователь
    resp = client.get(f"/tasks/{task_id}", headers=OTHER_USER)
    assert resp.status_code == 404
    # несуществующая
    resp = client.get("/tasks/9999", headers=USER)
    assert resp.status_code == 404


def test_delete_task_success(client):
    task_id = _create_task(client).json()["id"]
    resp = client.delete(f"/tasks/{task_id}", headers=USER)
    assert resp.status_code == 204
    resp = client.get(f"/tasks/{task_id}", headers=USER)
    assert resp.status_code == 404
