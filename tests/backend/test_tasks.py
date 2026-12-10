"""
Tests for tasks API endpoints.
"""
import pytest

import main


@pytest.fixture(autouse=True)
def reset_tasks():
    """Keep tests independent: tasks live in a module-level list."""
    main.tasks.clear()
    yield
    main.tasks.clear()


@pytest.fixture
def new_task():
    return {"title": "Check Q4 stock levels", "priority": "high", "dueDate": "2025-10-08"}


class TestTasksEndpoints:
    """Test suite for task-related endpoints."""

    def test_get_all_tasks_empty(self, client):
        """Test that the task list starts empty."""
        response = client.get("/api/tasks")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_task(self, client, new_task):
        """Test creating a task returns it with an id and pending status."""
        response = client.post("/api/tasks", json=new_task)
        assert response.status_code == 201

        task = response.json()
        assert isinstance(task["id"], str)
        assert task["title"] == new_task["title"]
        assert task["priority"] == "high"
        assert task["dueDate"] == "2025-10-08"
        assert task["status"] == "pending"

    def test_create_task_defaults_priority(self, client):
        """Test that priority defaults to medium."""
        response = client.post("/api/tasks", json={"title": "Call supplier", "dueDate": "2025-10-10"})
        assert response.status_code == 201
        assert response.json()["priority"] == "medium"

    def test_created_tasks_listed_newest_first(self, client, new_task):
        """Test that GET returns created tasks, newest first."""
        first = client.post("/api/tasks", json=new_task).json()
        second = client.post("/api/tasks", json={**new_task, "title": "Second"}).json()

        data = client.get("/api/tasks").json()
        assert [t["id"] for t in data] == [second["id"], first["id"]]

    def test_create_task_invalid_input(self, client, new_task):
        """Test that empty titles, bad priorities and missing dates are rejected."""
        assert client.post("/api/tasks", json={**new_task, "title": ""}).status_code == 422
        assert client.post("/api/tasks", json={**new_task, "priority": "urgent"}).status_code == 422
        assert client.post("/api/tasks", json={"title": "No date"}).status_code == 422

    def test_toggle_task(self, client, new_task):
        """Test that PATCH flips status pending -> completed -> pending."""
        task_id = client.post("/api/tasks", json=new_task).json()["id"]

        response = client.patch(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["status"] == "completed"

        response = client.patch(f"/api/tasks/{task_id}")
        assert response.json()["status"] == "pending"

    def test_delete_task(self, client, new_task):
        """Test deleting a task removes it from the list."""
        task_id = client.post("/api/tasks", json=new_task).json()["id"]

        response = client.delete(f"/api/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["id"] == task_id
        assert client.get("/api/tasks").json() == []

    @pytest.mark.parametrize("method", ["patch", "delete"])
    def test_nonexistent_task(self, client, method):
        """Test that toggling or deleting an unknown task returns 404."""
        response = getattr(client, method)("/api/tasks/nonexistent-999")
        assert response.status_code == 404

        data = response.json()
        assert "detail" in data
        assert "not found" in data["detail"].lower()
