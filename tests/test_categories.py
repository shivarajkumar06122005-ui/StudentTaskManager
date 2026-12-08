def test_create_category(client):
    response = client.post(
        "/categories/",
        json={"name": "Work"}
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Work"
    assert "id" in response.json()

def test_get_all_categories(client):
    client.post("/categories/", json={"name": "Work"})
    client.post("/categories/", json={"name": "Personal"})

    response = client.get("/categories/")

    assert response.status_code == 200
    assert len(response.json()) == 2

    category_names = [
        category["name"] for category in response.json()
    ]

    assert "Work" in category_names
    assert "Personal" in category_names

def test_duplicate_category_returns_409(client):
    client.post("/categories/", json={"name": "Work"})

    response = client.post(
        "/categories/",
        json={"name": "Work"}
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Category already exists"

def test_users_cannot_see_each_others_categories(client):
    # User A creates a category
    create_response = client.post(
        "/categories/",
        json={"name": "Private Work"}
    )

    assert create_response.status_code == 201

    # Register User B
    register_response = client.post(
        "/auth/register",
        json={
            "email": "userb@example.com",
            "password": "UserBPassword123"
        }
    )

    assert register_response.status_code == 201

    # Login as User B
    login_response = client.post(
        "/auth/token",
        data={
            "username": "userb@example.com",
            "password": "UserBPassword123"
        }
    )

    assert login_response.status_code == 200

    # Switch authentication to User B
    user_b_token = login_response.json()["access_token"]

    client.headers.update({
        "Authorization": f"Bearer {user_b_token}"
    })

    # User B retrieves categories
    response = client.get("/categories/")

    assert response.status_code == 200
    assert response.json() == []