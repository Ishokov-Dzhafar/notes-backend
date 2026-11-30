from app.main import app
from main import app as compatibility_app


def test_original_entrypoint_exposes_same_app():
    assert compatibility_app is app


def test_openapi_has_existing_api_routes(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert set(response.json()["paths"]) == {
        "/tasks",
        "/tasks/{task_id}",
        "/categories",
        "/categories/{id}",
    }
