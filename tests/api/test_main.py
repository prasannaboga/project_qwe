from fastapi.testclient import TestClient

from project_qwe.main import app

client = TestClient(app)


def test_read_root() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello from Project QWE"}


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_cors_preflight_allowed_origin() -> None:
    origin = "http://localhost:3000"
    response = client.options(
        "/todos",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type,Authorization",
        },
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == origin
    assert response.headers.get("access-control-allow-credentials") == "true"
    assert "POST" in response.headers.get("access-control-allow-methods", "")


def test_cors_preflight_disallowed_origin() -> None:
    response = client.options(
        "/todos",
        headers={
            "Origin": "https://evil.example.com",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_cors_actual_request_allowed_and_disallowed_origin(
    client: TestClient,
) -> None:
    allowed_origin = "http://127.0.0.1:3000"
    allowed_response = client.get("/todos", headers={"Origin": allowed_origin})
    assert allowed_response.status_code == 200
    assert allowed_response.headers.get("access-control-allow-origin") == allowed_origin
    assert allowed_response.headers.get("access-control-allow-credentials") == "true"

    disallowed_response = client.get(
        "/todos", headers={"Origin": "https://evil.example.com"}
    )
    assert disallowed_response.status_code == 200
    assert "access-control-allow-origin" not in disallowed_response.headers
