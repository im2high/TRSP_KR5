from tests.conftest import ADMIN, OTHER_USER, USER


def _create_task(client, headers, title="Task", priority=3, status="todo"):
    return client.post(
        "/tasks",
        json={"title": title, "priority": priority, "status": status},
        headers=headers,
    )


def test_users_me_returns_current_user(client):
    resp = client.get("/users/me", headers=USER)
    assert resp.status_code == 200
    assert resp.json() == {"id": 10, "role": "user"}


def test_no_user_header_401(client):
    resp = client.get("/users/me", headers={})
    assert resp.status_code == 401


def test_regular_user_forbidden_on_admin_stats(client):
    resp = client.get("/admin/stats", headers=USER)
    assert resp.status_code == 403


def test_admin_gets_stats(client):
    _create_task(client, USER, status="todo")
    _create_task(client, USER, status="in_progress")
    _create_task(client, OTHER_USER, status="done")

    resp = client.get("/admin/stats", headers=ADMIN)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_tasks"] == 3
    assert data["by_status"]["todo"] == 1
    assert data["by_status"]["in_progress"] == 1
    assert data["by_status"]["done"] == 1


def test_user_cannot_delete_foreign_task(client):
    task_id = _create_task(client, USER).json()["id"]
    resp = client.delete(f"/tasks/{task_id}", headers=OTHER_USER)
    assert resp.status_code == 404


def test_admin_can_delete_foreign_task(client):
    task_id = _create_task(client, USER).json()["id"]
    resp = client.delete(f"/admin/tasks/{task_id}", headers=ADMIN)
    assert resp.status_code == 204
    # задача действительно удалена
    resp = client.get(f"/tasks/{task_id}", headers=USER)
    assert resp.status_code == 404


def test_openapi_tags_present(client):
    schema = client.get("/openapi.json").json()
    tags = set()
    for path in schema["paths"].values():
        for method in path.values():
            for t in method.get("tags", []):
                tags.add(t)
    assert {"tasks", "users", "admin"}.issubset(tags)
