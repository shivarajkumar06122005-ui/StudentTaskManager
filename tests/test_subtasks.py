def test_create_subtask(client):
    # Create parent task
    task_response = client.post(
        "/tasks/",
        json={"title": "Learn FastAPI"}
    )

    task_id = task_response.json()["id"]

    # Create subtask
    response = client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Learn API routing"}
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Learn API routing"
    assert response.json()["completed"] is False
    assert response.json()["task_id"] == task_id

def test_get_all_subtasks(client):
    task_response = client.post(
        "/tasks/",
        json={"title": "Learn Python"}
    )

    task_id = task_response.json()["id"]

    client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Learn variables"}
    )

    client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Learn functions"}
    )

    response = client.get(
        f"/tasks/{task_id}/subtasks"
    )

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["title"] == "Learn variables"
    assert response.json()[1]["title"] == "Learn functions"

def test_get_single_subtask(client):
    task_response = client.post(
        "/tasks/",
        json={"title": "Learn Python"}
    )

    task_id = task_response.json()["id"]

    subtask_response = client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Learn functions"}
    )

    subtask_id = subtask_response.json()["id"]

    response = client.get(
        f"/tasks/{task_id}/subtasks/{subtask_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == subtask_id
    assert response.json()["title"] == "Learn functions"
    assert response.json()["task_id"] == task_id

def test_update_subtask(client):
    task_response = client.post(
        "/tasks/",
        json={"title": "Learn Python"}
    )

    task_id = task_response.json()["id"]

    subtask_response = client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Learn variables"}
    )

    subtask_id = subtask_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}/subtasks/{subtask_id}",
        json={
            "title": "Practice Python variables",
            "completed": True
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Practice Python variables"
    assert response.json()["completed"] is True

def test_delete_subtask(client):
    task_response = client.post(
        "/tasks/",
        json={"title": "Learn Python"}
    )

    task_id = task_response.json()["id"]

    subtask_response = client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Learn loops"}
    )

    subtask_id = subtask_response.json()["id"]

    response = client.delete(
        f"/tasks/{task_id}/subtasks/{subtask_id}"
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/tasks/{task_id}/subtasks/{subtask_id}"
    )

    assert get_response.status_code == 404

def test_users_cannot_access_each_others_subtasks(client):
    # User A creates a task
    task_response = client.post(
        "/tasks/",
        json={"title": "User A Private Task"}
    )

    task_id = task_response.json()["id"]

    # User A creates a subtask
    subtask_response = client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "User A Private Subtask"}
    )

    subtask_id = subtask_response.json()["id"]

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

    # User B tries to access User A's subtasks
    response = client.get(
        f"/tasks/{task_id}/subtasks/{subtask_id}"
    )

    assert response.status_code == 404

def test_update_subtask_with_empty_data(client):
    task_response = client.post(
        "/tasks/",
        json={"title": "Test Task"}
    )

    task_id = task_response.json()["id"]

    subtask_response = client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Test Subtask"}
    )

    subtask_id = subtask_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}/subtasks/{subtask_id}",
        json={}
    )

    assert response.status_code == 422

def test_update_subtask_with_null_title(client):
    task_response = client.post(
        "/tasks/",
        json={"title": "Test Task"}
    )

    task_id = task_response.json()["id"]

    subtask_response = client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Test Subtask"}
    )

    subtask_id = subtask_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}/subtasks/{subtask_id}",
        json={"title": None}
    )

    assert response.status_code == 422

def test_update_subtask_with_null_completed(client):
    task_response = client.post(
        "/tasks/",
        json={"title": "Test Task"}
    )

    task_id = task_response.json()["id"]

    subtask_response = client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Test Subtask"}
    )

    subtask_id = subtask_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}/subtasks/{subtask_id}",
        json={"completed": None}
    )

    assert response.status_code == 422

def test_deleting_task_also_deletes_subtasks(client):
    # Create parent task
    task_response = client.post(
        "/tasks/",
        json={"title": "Parent Task"}
    )

    task_id = task_response.json()["id"]

    # Create subtask
    subtask_response = client.post(
        f"/tasks/{task_id}/subtasks",
        json={"title": "Child Subtask"}
    )

    subtask_id = subtask_response.json()["id"]

    # Delete parent task
    delete_response = client.delete(f"/tasks/{task_id}")

    assert delete_response.status_code == 200

    # Verify subtask no longer exists in database
    from app.database.test_connection import TestingSessionLocal
    from app.models.subtask import Subtask

    db = TestingSessionLocal()

    try:
        deleted_subtask = db.query(Subtask).filter(
            Subtask.id == subtask_id
        ).first()

        assert deleted_subtask is None
    finally:
        db.close()