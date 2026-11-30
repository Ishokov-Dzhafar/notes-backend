from uuid import UUID


def test_categories_start_empty(client):
    response = client.get("/categories")
    assert response.status_code == 200
    assert response.json() == []


def test_category_crud(client):
    response = client.post("/categories", json={"name": "Work"})
    assert response.status_code == 201
    assert response.json() is None
    category = client.get("/categories").json()[0]
    assert str(UUID(category["id"])) == category["id"]
    assert category["name"] == "Work"

    response = client.patch(f"/categories/{category['id']}", json={"name": "Home"})
    assert response.status_code == 200
    assert response.json() is None
    assert client.get("/categories").json() == [{**category, "name": "Home"}]

    response = client.delete(f"/categories/{category['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/categories").json() == []


def test_missing_category_mutations_are_noops(client):
    response = client.patch("/categories/missing", json={"name": "Home"})
    assert response.status_code == 200
    assert response.json() is None
    assert client.delete("/categories/missing").status_code == 204
    assert client.get("/categories").json() == []


def test_category_name_is_required(client):
    assert client.post("/categories", json={}).status_code == 422
    assert client.patch("/categories/missing", json={}).status_code == 422
