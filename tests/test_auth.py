from fastapi.testclient import TestClient

from tests.helpers import TEST_USER


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_points_to_docs(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["docs"] == "/docs"


def test_register_normalizes_email_and_returns_user(client: TestClient) -> None:
    response = client.post(
        "/auth/register",
        json={"email": "  FELIPE@Example.com ", "password": "senha-forte-123"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "felipe@example.com"
    assert "password" not in body


def test_duplicate_email_is_rejected(client: TestClient) -> None:
    assert client.post("/auth/register", json=TEST_USER).status_code == 201
    response = client.post("/auth/register", json=TEST_USER)
    assert response.status_code == 409


def test_login_returns_token_and_me_returns_user(client: TestClient, auth_headers: dict) -> None:
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == TEST_USER["email"]


def test_login_with_wrong_password_is_rejected(client: TestClient) -> None:
    client.post("/auth/register", json=TEST_USER)
    response = client.post(
        "/auth/login",
        data={"username": TEST_USER["email"], "password": "senha-errada"},
    )
    assert response.status_code == 401


def test_short_password_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/auth/register",
        json={"email": "outro@example.com", "password": "123"},
    )
    assert response.status_code == 422


def test_me_without_token_is_rejected(client: TestClient) -> None:
    assert client.get("/auth/me").status_code == 401


def test_me_with_invalid_token_is_rejected(client: TestClient) -> None:
    response = client.get("/auth/me", headers={"Authorization": "Bearer token-invalido"})
    assert response.status_code == 401
