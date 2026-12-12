from uuid import UUID


def test_tasks_start_empty(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.json() == []


def test_create_and_list_task(client):
    response = client.post("/tasks", json={"title": "Portfolio"})
    assert response.status_code == 201
    task = response.json()
    assert str(UUID(task["id"])) == task["id"]
    assert task == {"id": task["id"], "title": "Portfolio", "completed": False, "category_id": None}
    assert client.get("/tasks").json() == [task]


def test_task_title_is_required(client):
    assert client.post("/tasks", json={}).status_code == 422
