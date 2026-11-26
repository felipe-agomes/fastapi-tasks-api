from fastapi.testclient import TestClient


def create_task(
    client: TestClient,
    headers: dict[str, str],
    **overrides: object,
) -> dict:
    payload = {
        "title": "Revisar integração de folha",
        "description": "Conferir retry e sincronização com o Oracle.",
        "priority": "high",
        **overrides,
    }
    response = client.post("/tasks", json=payload, headers=headers)
    assert response.status_code == 201
    return response.json()


def test_create_and_get_task(client: TestClient, auth_headers: dict) -> None:
    task = create_task(client, auth_headers)
    assert task["id"] == 1
    assert task["status"] == "todo"
    assert task["priority"] == "high"

    response = client.get(f"/tasks/{task['id']}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["title"] == task["title"]


def test_update_task(client: TestClient, auth_headers: dict) -> None:
    task = create_task(client, auth_headers)

    response = client.patch(
        f"/tasks/{task['id']}",
        json={"status": "done", "priority": "low", "description": None},
        headers=auth_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "done"
    assert body["priority"] == "low"
    assert body["description"] is None
    assert body["title"] == task["title"]


def test_delete_task(client: TestClient, auth_headers: dict) -> None:
    task = create_task(client, auth_headers)

    response = client.delete(f"/tasks/{task['id']}", headers=auth_headers)
    assert response.status_code == 204

    assert client.get(f"/tasks/{task['id']}", headers=auth_headers).status_code == 404


def test_missing_task_returns_404(client: TestClient, auth_headers: dict) -> None:
    assert client.get("/tasks/999", headers=auth_headers).status_code == 404


def test_tasks_are_isolated_per_user(client: TestClient, auth_headers: dict) -> None:
    task = create_task(client, auth_headers)

    client.post(
        "/auth/register",
        json={"email": "outra@example.com", "password": "senha-forte-123"},
    )
    login = client.post(
        "/auth/login",
        data={"username": "outra@example.com", "password": "senha-forte-123"},
    )
    other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    assert client.get(f"/tasks/{task['id']}", headers=other_headers).status_code == 404
    page = client.get("/tasks", headers=other_headers).json()
    assert page["total"] == 0


def test_filter_by_status_and_priority(client: TestClient, auth_headers: dict) -> None:
    create_task(client, auth_headers, title="A", status="todo", priority="low")
    create_task(client, auth_headers, title="B", status="done", priority="high")
    create_task(client, auth_headers, title="C", status="done", priority="low")

    response = client.get(
        "/tasks",
        params={"status": "done", "priority": "low"},
        headers=auth_headers,
    )
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["title"] == "C"


def test_pagination(client: TestClient, auth_headers: dict) -> None:
    for index in range(5):
        create_task(client, auth_headers, title=f"Tarefa {index}")

    response = client.get(
        "/tasks",
        params={"limit": 2, "offset": 2},
        headers=auth_headers,
    )
    body = response.json()
    assert body["total"] == 5
    assert body["limit"] == 2
    assert body["offset"] == 2
    assert len(body["items"]) == 2
    assert body["items"][0]["title"] == "Tarefa 2"


def test_invalid_status_is_rejected(client: TestClient, auth_headers: dict) -> None:
    response = client.post(
        "/tasks",
        json={"title": "Inválida", "status": "archived"},
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_tasks_require_authentication(client: TestClient) -> None:
    assert client.get("/tasks").status_code == 401
