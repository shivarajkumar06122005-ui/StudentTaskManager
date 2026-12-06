from datetime import datetime
def test_create_task(client):
    response = client.post(
        "/tasks/",
        json={
            "title": "Learn FastAPI",
            "description": "Practice backend development",
            "completed": False
        }
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Learn FastAPI"
    assert response.json()["completed"] is False
    assert response.json()["priority"] == "medium"

def test_create_task_with_different_priorities(client):
    priorities = ["low", "medium", "high"]

    for priority in priorities:
        response = client.post(
            "/tasks/",
            json={
                "title": f"Test {priority} priority",
                "priority": priority
            }
        )

        assert response.status_code == 201
        assert response.json()["priority"] == priority

def test_create_task_with_invalid_priority_returns_422(client):
    response = client.post(
        "/tasks/",
        json={
            "title": "Invalid Priority Task",
            "priority": "urgent"
        }
    )

    assert response.status_code == 422

def test_filter_tasks_by_priority(client):
    priorities = ["low", "medium", "high"]

    for priority in priorities:
        client.post(
            "/tasks/",
            json={
                "title": f"{priority} task",
                "priority": priority
            }
        )

    response = client.get("/tasks/?priority=high")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["priority"] == "high"

def test_get_all_tasks(client):
    client.post(
        "/tasks/",
        json={"title": "Completed Task", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Pending Task", "completed": False}
    )

    response = client.get("/tasks/")

    assert response.status_code == 200
    assert len(response.json()) == 2

def test_filter_completed_tasks(client):
    client.post(
        "/tasks/",
        json={"title": "Completed Task", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Pending Task", "completed": False}
    )

    response = client.get("/tasks/?completed=true")

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["title"] == "Completed Task"
    assert tasks[0]["completed"] is True

def test_search_tasks(client):
    client.post(
        "/tasks/",
        json={"title": "Learn Python", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Build Java Project", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Practice Python Backend", "completed": True}
    )

    response = client.get("/tasks/?search=Python")

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 2

    titles = [task["title"] for task in tasks]

    assert "Learn Python" in titles
    assert "Practice Python Backend" in titles
    assert "Build Java Project" not in titles

def test_search_tasks_case_insensitive(client):
    client.post(
        "/tasks/",
        json={"title": "Learn Python Backend", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Build Java Project", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Practice Python Backend", "completed": True}
    )

    response = client.get("/tasks/?search=python")

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 2

    titles = [task["title"] for task in tasks]

    assert "Learn Python Backend" in titles
    assert "Practice Python Backend" in titles
    assert "Build Java Project" not in titles

def test_search_tasks_no_results(client):
    client.post(
        "/tasks/",
        json={"title": "Learn Python Backend", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Build Java Project", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Practice Python Backend", "completed": True}
    )

    response = client.get("/tasks/?search=Django")

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 0

    assert tasks == []

def test_search_tasks_by_description(client):
    client.post(
        "/tasks/",
        json={"title": "Learn Python", "description": "Backend development", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Build Java Project", "description": "Frontend development", "completed": True}
    )

    response = client.get("/tasks/?search=development")

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 2

    descriptions = [task["description"] for task in tasks]

    assert "Backend development" in descriptions
    assert "Frontend development" in descriptions

def test_search_tasks_with_completion_filter(client):
    client.post(
        "/tasks/",
        json={
            "title" : "Learn Python",
            "description" : "Backend development",
            "completed" : True
        }
    )

    client.post(
        "/tasks/",
        json={
            "title" : "Learn Python",
            "description" : "Backend development",
            "completed" : False
        }
    )

    response = client.get(
        "/tasks/?search=Python&completed=true"
    )

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["completed"] is True
    assert "Python" in tasks[0]["title"]


def test_filter_pending_tasks(client):
    client.post(
        "/tasks/",
        json={"title": "Completed Task", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Pending Task", "completed": False}
    )

    response = client.get("/tasks/?completed=false")

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["title"] == "Pending Task"
    assert tasks[0]["completed"] is False

def test_filter_completed_tasks_with_sorting(client):
    client.post(
        "/tasks/",
        json={"title": "Zebra", "completed": True}
    )
    client.post(
        "/tasks/",
        json={"title": "Apple", "completed": True}
    )
    client.post(
        "/tasks/",
        json={"title": "Mango", "completed": False}
    )

    response = client.get(
        "/tasks/?completed=true&sort_by=title&order=asc"
    )

    assert response.status_code == 200

    tasks = response.json()

    titles = [task["title"] for task in tasks]

    assert titles == ["Apple", "Zebra"]
    assert all(task["completed"] is True for task in tasks)

def test_filter_completed_tasks_with_pagination(client):
    client.post(
        "/tasks/",
        json={"title": "Task A", "completed": True}
    )
    client.post(
        "/tasks/",
        json={"title": "Task B", "completed": False}
    )
    client.post(
        "/tasks/",
        json={"title": "Task C", "completed": True}
    )

    response = client.get(
        "/tasks/?completed=true&skip=0&limit=1"
    )

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["completed"] is True

def test_sort_tasks_by_title_ascending(client):
    client.post("/tasks/", json={"title": "Zebra"})
    client.post("/tasks/", json={"title": "Apple"})
    client.post("/tasks/", json={"title": "Mango"})

    response = client.get("/tasks/?sort_by=title&order=asc")

    assert response.status_code == 200

    titles = [task["title"] for task in response.json()]

    assert titles == ["Apple", "Mango", "Zebra"]

def test_sort_tasks_by_id_descending(client):
    client.post("/tasks/", json={"title": "First"})
    client.post("/tasks/", json={"title": "Second"})
    client.post("/tasks/", json={"title": "Third"})

    response = client.get("/tasks/?sort_by=id&order=desc")

    assert response.status_code == 200

    task_ids = [task["id"] for task in response.json()]

    assert task_ids == sorted(task_ids, reverse=True)

def test_sort_tasks_by_completed_ascending(client):
    client.post(
        "/tasks/",
        json={"title": "Completed Task", "completed": True}
    )
    client.post(
        "/tasks/",
        json={"title": "Pending Task", "completed": False}
    )

    response = client.get("/tasks/?sort_by=completed&order=asc")

    assert response.status_code == 200

    completed_values = [
        task["completed"] for task in response.json()
    ]

    assert completed_values == [False, True]


def test_get_single_task(client):
    create_response = client.post(
        "/tasks/",
        json={"title": "Learn MySQL"}
    )

    task_id = create_response.json()["id"]

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Learn MySQL"


def test_update_task(client):
    create_response = client.post(
        "/tasks/",
        json={"title": "Learn Python"}
    )

    task_id = create_response.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        json={
            "title": "Learn Advanced Python",
            "description": "Updated task",
            "completed": True,
            "priority": "high"
        }
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Learn Advanced Python"
    assert response.json()["completed"] is True
    assert response.json()["priority"] == "high"


def test_delete_task(client):
    create_response = client.post(
        "/tasks/",
        json={"title": "Delete this task"}
    )

    task_id = create_response.json()["id"]

    response = client.delete(f"/tasks/{task_id}")

    assert response.status_code == 200

    check_response = client.get(f"/tasks/{task_id}")

    assert check_response.status_code == 404

def test_unauthorized_access(client):
    # Remove the JWT authentication header
    client.headers.pop("Authorization", None)

    response = client.get("/tasks/")

    assert response.status_code == 401


def test_users_cannot_access_each_others_tasks(client):
    # User A creates a task
    task_response = client.post(
        "/tasks/",
        json={
            "title": "User A Private Task",
            "description": "This task belongs to User A",
            "completed": False
        }
    )

    assert task_response.status_code == 201
    task_id = task_response.json()["id"]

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

    # User B tries to access User A's task
    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_invalid_sort_by_returns_422(client):
    response = client.get("/tasks/?sort_by=date")

    assert response.status_code == 422


def test_invalid_sort_order_returns_422(client):
    response = client.get("/tasks/?order=random")

    assert response.status_code == 422

def test_create_task_includes_created_at(client):
    response = client.post(
        "/tasks/",
        json={"title": "Learn Date Filtering"}
    )

    assert response.status_code == 201

    task = response.json()

    assert "created_at" in task
    assert datetime.fromisoformat(task["created_at"])

def test_filter_tasks_by_start_date(client):
    from datetime import datetime

    create_response = client.post(
        "/tasks/",
        json={"title": "Test Start Date"}
    )

    created_at = datetime.fromisoformat(
        create_response.json()["created_at"]
    )

    created_date = created_at.date().isoformat()

    response = client.get(
        f"/tasks/?start_date={created_date}"
    )

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["title"] == "Test Start Date"

def test_filter_tasks_by_end_date(client):
    from datetime import datetime

    create_response = client.post(
        "/tasks/",
        json={"title": "Test End Date"}
    )

    created_at = datetime.fromisoformat(
        create_response.json()["created_at"]
    )

    created_date = created_at.date().isoformat()

    response = client.get(
        f"/tasks/?end_date={created_date}"
    )

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["title"] == "Test End Date"

def test_filter_tasks_by_date_range(client):
    from datetime import datetime

    create_response = client.post(
        "/tasks/",
        json={"title": "Test Date Range"}
    )

    created_at = datetime.fromisoformat(
        create_response.json()["created_at"]
    )

    created_date = created_at.date().isoformat()

    response = client.get(
        f"/tasks/?start_date={created_date}&end_date={created_date}"
    )

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["title"] == "Test Date Range"

def test_invalid_date_range_returns_400(client):
    response = client.get(
        "/tasks/?start_date=2026-12-03&end_date=2026-12-02"
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "start_date cannot be later than end_date"
    )

def test_get_task_statistics(client):
    client.post(
        "/tasks/",
        json={"title": "Task 1", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Task 2", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "Task 3", "completed": False}
    )

    response = client.get("/tasks/stats")

    assert response.status_code == 200

    stats = response.json()

    assert stats["total_tasks"] == 3
    assert stats["completed_tasks"] == 2
    assert stats["pending_tasks"] == 1
    assert stats["completion_percentage"] == 66.67

def test_get_task_statistics_with_no_tasks(client):
    response = client.get("/tasks/stats")

    assert response.status_code == 200

    stats = response.json()

    assert stats["total_tasks"] == 0
    assert stats["completed_tasks"] == 0
    assert stats["pending_tasks"] == 0
    assert stats["completion_percentage"] == 0

def test_task_statistics_are_user_specific(client):
    # User A creates two tasks
    client.post(
        "/tasks/",
        json={"title": "User A Task 1", "completed": True}
    )

    client.post(
        "/tasks/",
        json={"title": "User A Task 2", "completed": False}
    )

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

    # User B creates one completed task
    client.post(
        "/tasks/",
        json={"title": "User B Task", "completed": True}
    )

    # Check User B's statistics
    response = client.get("/tasks/stats")

    assert response.status_code == 200

    stats = response.json()

    assert stats["total_tasks"] == 1
    assert stats["completed_tasks"] == 1
    assert stats["pending_tasks"] == 0
    assert stats["completion_percentage"] == 100.0

def test_invalid_priority_filter_returns_422(client):
    response = client.get("/tasks/?priority=urgent")

    assert response.status_code == 422

def test_sort_tasks_by_priority_ascending(client):
    priorities = ["medium", "high", "low"]

    for priority in priorities:
        client.post(
            "/tasks/",
            json={
                "title": f"{priority} task",
                "priority": priority
            }
        )

    response = client.get("/tasks/?sort_by=priority&order=asc")

    assert response.status_code == 200

    returned_priorities = [
        task["priority"] for task in response.json()
    ]

    assert returned_priorities == ["high", "low", "medium"]
