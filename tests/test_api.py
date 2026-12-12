import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_and_read_task():
    response = client.post(
        "/tasks/",
        json={"title": "Test Pytest Task", "priority": "high"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Pytest Task"
    assert data["priority"] == "high"
    task_id = data["id"]

    get_res = client.get(f"/tasks/{task_id}")
    assert get_res.status_code == 200

    patch_res = client.patch(f"/tasks/{task_id}", json={"is_completed": True})
    assert patch_res.status_code == 200
    assert patch_res.json()["is_completed"] is True

    del_res = client.delete(f"/tasks/{task_id}")
    assert del_res.status_code == 204