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

def test_get_category_by_id(client):
    create_response = client.post(
        "/categories/",
        json={"name": "Work"}
    )

    category_id = create_response.json()["id"]

    response = client.get(f"/categories/{category_id}")

    assert response.status_code == 200
    assert response.json()["id"] == category_id
    assert response.json()["name"] == "Work"

def test_get_nonexistent_category_returns_404(client):
    response = client.get("/categories/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Category not found"

def test_users_cannot_access_each_others_categories(client):
    # User A creates a category
    category_response = client.post(
        "/categories/",
        json={"name": "Private Work"}
    )

    category_id = category_response.json()["id"]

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

    # User B tries to access User A's category
    response = client.get(f"/categories/{category_id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Category not found"

def test_update_category(client):
    # Create a category
    create_response = client.post(
        "/categories/",
        json={"name": "Work"}
    )

    category_id = create_response.json()["id"]

    # Update the category
    response = client.put(
        f"/categories/{category_id}",
        json={"name": "Office"}
    )

    assert response.status_code == 200
    assert response.json()["id"] == category_id
    assert response.json()["name"] == "Office"

def test_update_category_duplicate_name_returns_409(client):
    # Create first category
    client.post(
        "/categories/",
        json={"name": "Work"}
    )

    # Create second category
    second_response = client.post(
        "/categories/",
        json={"name": "Personal"}
    )

    category_id = second_response.json()["id"]

    # Rename Personal to Work
    response = client.put(
        f"/categories/{category_id}",
        json={"name": "Work"}
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Category already exists"

def test_update_nonexistent_category_returns_404(client):
    response = client.put(
        "/categories/99999",
        json={"name": "Office"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Category not found"

def test_users_cannot_update_each_others_categories(client):
    # User A creates a category
    category_response = client.post(
        "/categories/",
        json={"name": "Private Work"}
    )

    category_id = category_response.json()["id"]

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

    # User B tries to update User A's category
    response = client.put(
        f"/categories/{category_id}",
        json={"name": "Hacked Category"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Category not found"

def test_delete_category(client):
    create_response = client.post(
        "/categories/",
        json={"name": "Work"}
    )

    category_id = create_response.json()["id"]

    response = client.delete(
        f"/categories/{category_id}"
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/categories/{category_id}"
    )

    assert get_response.status_code == 404

def test_delete_nonexistent_category(client):
    response = client.delete("/categories/999999")

    assert response.status_code == 404

def test_users_cannot_delete_each_others_categories(client):
    # User A creates a category
    create_response = client.post(
        "/categories/",
        json={"name": "Private"}
    )

    category_id = create_response.json()["id"]

    # Register and login as User B
    client.post(
        "/auth/register",
        json={
            "email": "userb@example.com",
            "password": "password123"
        }
    )

    login_response = client.post(
        "/auth/token",
        data={
            "username": "userb@example.com",
            "password": "password123"
        }
    )

    token = login_response.json()["access_token"]

    client.headers.update({
        "Authorization": f"Bearer {token}"
    })

    # User B tries to delete User A's category
    response = client.delete(
        f"/categories/{category_id}"
    )

    assert response.status_code == 404

def test_cannot_delete_category_with_assigned_tasks(client):
    # Create a category
    category_response = client.post(
        "/categories/",
        json={"name": "Work"}
    )

    category_id = category_response.json()["id"]

    # Create a task assigned to that category
    task_response = client.post(
        "/tasks/",
        json={
            "title": "Complete project",
            "category_id": category_id
        }
    )

    assert task_response.status_code == 201
    assert task_response.json()["category_id"] == category_id

    # Try to delete the category
    response = client.delete(
        f"/categories/{category_id}"
    )

    assert response.status_code == 409

def test_cannot_create_task_with_another_users_category(client):
    # User A creates a category
    category_response = client.post(
        "/categories/",
        json={"name": "Private"}
    )

    category_id = category_response.json()["id"]

    # Register User B
    client.post(
        "/auth/register",
        json={
            "email": "userb@example.com",
            "password": "password123"
        }
    )

    # Login as User B
    login_response = client.post(
        "/auth/token",
        data={
            "username": "userb@example.com",
            "password": "password123"
        }
    )

    token = login_response.json()["access_token"]

    client.headers.update({
        "Authorization": f"Bearer {token}"
    })

    # User B tries to use User A's category
    response = client.post(
        "/tasks/",
        json={
            "title": "Unauthorized task",
            "category_id": category_id
        }
    )

    assert response.status_code == 404