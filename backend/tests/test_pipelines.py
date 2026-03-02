"""Pipeline module tests"""
from unittest.mock import patch, MagicMock


def test_list_pipelines_empty(client, auth_headers):
    """Empty pipeline list"""
    resp = client.get("/api/v1/pipelines", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["items"] == []
    assert data["total"] == 0


def test_create_pipeline(client, auth_headers):
    """Create a pipeline"""
    resp = client.post("/api/v1/pipelines", json={
        "name": "test-pipeline",
        "description": "A test pipeline",
        "retry_count": 2
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["code"] == 0
    data = resp.json()["data"]
    assert data["name"] == "test-pipeline"
    assert data["description"] == "A test pipeline"
    assert data["retry_count"] == 2
    assert data["status"] == "active"


def test_get_pipeline_detail(client, auth_headers):
    """Get pipeline detail with nodes and edges"""
    create_resp = client.post("/api/v1/pipelines", json={
        "name": "detail-pipeline",
        "description": "test"
    }, headers=auth_headers)
    p_id = create_resp.json()["data"]["id"]

    resp = client.get(f"/api/v1/pipelines/{p_id}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["id"] == p_id
    assert "nodes" in data
    assert "edges" in data


def test_get_pipeline_not_found(client, auth_headers):
    """Get nonexistent pipeline returns 404"""
    resp = client.get("/api/v1/pipelines/9999", headers=auth_headers)
    assert resp.status_code == 404


def test_update_pipeline(client, auth_headers):
    """Update pipeline"""
    create_resp = client.post("/api/v1/pipelines", json={
        "name": "old-pipeline",
        "description": "old desc"
    }, headers=auth_headers)
    p_id = create_resp.json()["data"]["id"]

    resp = client.put(f"/api/v1/pipelines/{p_id}", json={
        "name": "new-pipeline",
        "description": "new desc"
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["name"] == "new-pipeline"
    assert data["description"] == "new desc"


def test_update_pipeline_nodes(client, auth_headers):
    """Update pipeline nodes and edges"""
    create_resp = client.post("/api/v1/pipelines", json={
        "name": "nodes-pipeline",
        "description": "test"
    }, headers=auth_headers)
    p_id = create_resp.json()["data"]["id"]

    resp = client.put(f"/api/v1/pipelines/{p_id}/nodes", json={
        "nodes": [
            {
                "id": 1,
                "node_type": "script",
                "name": "Build",
                "config": {},
                "script": "echo build",
                "position_x": 0,
                "position_y": 0,
                "order_index": 0
            },
            {
                "id": 2,
                "node_type": "script",
                "name": "Test",
                "config": {},
                "script": "echo test",
                "position_x": 200,
                "position_y": 0,
                "order_index": 1
            }
        ],
        "edges": [
            {
                "source_node_id": 1,
                "target_node_id": 2,
                "condition": ""
            }
        ]
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data["nodes"]) == 2
    assert len(data["edges"]) == 1


def test_run_pipeline(client, auth_headers):
    """Run a pipeline creates a task"""
    # Create machine
    machine_resp = client.post("/api/v1/machines", json={
        "name": "run-machine",
        "ip": "127.0.0.1",
        "port": 22
    }, headers=auth_headers)
    machine_id = machine_resp.json()["data"]["id"]

    # Create pipeline
    pipeline_resp = client.post("/api/v1/pipelines", json={
        "name": "run-pipeline",
        "description": "test"
    }, headers=auth_headers)
    pipeline_id = pipeline_resp.json()["data"]["id"]

    # Run pipeline (mock the async task execution)
    with patch("app.services.task_service.run_task_async"):
        resp = client.post(f"/api/v1/pipelines/{pipeline_id}/run", json={
            "machine_id": machine_id
        }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["pipeline_id"] == pipeline_id
    assert data["machine_id"] == machine_id
    assert data["status"] == "pending"


def test_run_pipeline_without_machine(client, auth_headers):
    """Run pipeline without specifying machine"""
    pipeline_resp = client.post("/api/v1/pipelines", json={
        "name": "no-machine-pipeline",
        "description": "test"
    }, headers=auth_headers)
    pipeline_id = pipeline_resp.json()["data"]["id"]

    with patch("app.services.task_service.run_task_async"):
        resp = client.post(f"/api/v1/pipelines/{pipeline_id}/run", json={},
                           headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["machine_id"] is None


def test_update_pipeline_cron(client, auth_headers):
    """Update cron schedule"""
    create_resp = client.post("/api/v1/pipelines", json={
        "name": "cron-pipeline",
        "description": "test"
    }, headers=auth_headers)
    p_id = create_resp.json()["data"]["id"]

    with patch("app.core.scheduler.scheduler") as mock_sched:
        mock_sched.get_job = MagicMock(return_value=None)
        mock_sched.add_job = MagicMock()
        resp = client.put(f"/api/v1/pipelines/{p_id}/cron", json={
            "cron_expr": "0 2 * * *",
            "status": "active"
        }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["cron_expr"] == "0 2 * * *"


def test_delete_pipeline(client, auth_headers):
    """Delete pipeline"""
    create_resp = client.post("/api/v1/pipelines", json={
        "name": "del-pipeline",
        "description": "test"
    }, headers=auth_headers)
    p_id = create_resp.json()["data"]["id"]

    resp = client.delete(f"/api/v1/pipelines/{p_id}", headers=auth_headers)
    assert resp.status_code == 200

    # Verify deleted
    resp = client.get(f"/api/v1/pipelines/{p_id}", headers=auth_headers)
    assert resp.status_code == 404


def test_list_pipelines_filter(client, auth_headers):
    """Filter pipelines by name and status"""
    client.post("/api/v1/pipelines", json={
        "name": "alpha-pipe",
        "description": "test"
    }, headers=auth_headers)
    client.post("/api/v1/pipelines", json={
        "name": "beta-pipe",
        "description": "test"
    }, headers=auth_headers)

    resp = client.get("/api/v1/pipelines?name=alpha", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["total"] == 1
