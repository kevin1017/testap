"""Task module tests"""
from unittest.mock import patch


def _create_pipeline_and_task(client, auth_headers):
    """Helper: create a pipeline and run it to get a task"""
    pipeline_resp = client.post("/api/v1/pipelines", json={
        "name": "task-test-pipeline",
        "description": "test"
    }, headers=auth_headers)
    pipeline_id = pipeline_resp.json()["data"]["id"]

    with patch("app.services.task_service.run_task_async"):
        run_resp = client.post(f"/api/v1/pipelines/{pipeline_id}/run", json={},
                               headers=auth_headers)
    task_data = run_resp.json()["data"]
    return pipeline_id, task_data["id"]


def test_list_tasks_empty(client, auth_headers):
    """Empty task list"""
    resp = client.get("/api/v1/tasks", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["items"] == []
    assert data["total"] == 0


def test_get_task_detail(client, auth_headers):
    """Get task detail"""
    pipeline_id, task_id = _create_pipeline_and_task(client, auth_headers)

    resp = client.get(f"/api/v1/tasks/{task_id}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["id"] == task_id
    assert data["pipeline_id"] == pipeline_id
    assert data["status"] == "pending"


def test_get_task_not_found(client, auth_headers):
    """Get nonexistent task returns 404"""
    resp = client.get("/api/v1/tasks/9999", headers=auth_headers)
    assert resp.status_code == 404


def test_list_tasks_with_filters(client, auth_headers):
    """List tasks with status filter"""
    _create_pipeline_and_task(client, auth_headers)

    resp = client.get("/api/v1/tasks?status=pending", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["total"] >= 1


def test_stop_pending_task(client, auth_headers):
    """Stop a pending task"""
    _, task_id = _create_pipeline_and_task(client, auth_headers)

    resp = client.post(f"/api/v1/tasks/{task_id}/stop", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["status"] == "stopped"


def test_stop_already_stopped_task(client, auth_headers):
    """Cannot stop an already stopped task"""
    _, task_id = _create_pipeline_and_task(client, auth_headers)

    # Stop first
    client.post(f"/api/v1/tasks/{task_id}/stop", headers=auth_headers)

    # Try to stop again
    resp = client.post(f"/api/v1/tasks/{task_id}/stop", headers=auth_headers)
    assert resp.status_code == 400


def test_get_task_logs(client, auth_headers):
    """Get task logs endpoint returns valid response"""
    _, task_id = _create_pipeline_and_task(client, auth_headers)

    resp = client.get(f"/api/v1/tasks/{task_id}/logs", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert isinstance(data["items"], list)
    assert isinstance(data["total"], int)


def test_list_tasks_pagination(client, auth_headers):
    """Tasks pagination"""
    for _ in range(3):
        _create_pipeline_and_task(client, auth_headers)

    resp = client.get("/api/v1/tasks?page=1&page_size=2", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data["items"]) == 2
    assert data["total"] == 3


def test_list_tasks_filter_by_pipeline(client, auth_headers):
    """Filter tasks by pipeline_id"""
    pipeline_id, _ = _create_pipeline_and_task(client, auth_headers)

    resp = client.get(f"/api/v1/tasks?pipeline_id={pipeline_id}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["total"] >= 1
    for item in data["items"]:
        assert item["pipeline_id"] == pipeline_id
