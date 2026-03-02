"""Report module tests"""
from unittest.mock import patch
from app.models.models import Report, Task, Pipeline
from app.services.report_service import generate_report
from datetime import datetime, timezone


def _create_task_with_report(client, auth_headers, db):
    """Helper: create pipeline, task, and generate report"""
    pipeline_resp = client.post("/api/v1/pipelines", json={
        "name": "report-pipeline",
        "description": "test"
    }, headers=auth_headers)
    pipeline_id = pipeline_resp.json()["data"]["id"]

    with patch("app.services.task_service.run_task_async"):
        run_resp = client.post(f"/api/v1/pipelines/{pipeline_id}/run", json={},
                               headers=auth_headers)
    task_id = run_resp.json()["data"]["id"]

    # Manually mark task as success and generate report
    task = db.query(Task).filter(Task.id == task_id).first()
    task.status = "success"
    task.started_at = datetime.now(timezone.utc)
    task.finished_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(task)

    report = generate_report(db, task)
    return pipeline_id, task_id, report


def test_list_reports_empty(client, auth_headers):
    """Empty report list"""
    resp = client.get("/api/v1/reports", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["items"] == []
    assert data["total"] == 0


def test_get_report_statistics_empty(client, auth_headers):
    """Statistics with no data"""
    resp = client.get("/api/v1/reports/statistics", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert isinstance(data, list)


def test_get_report_detail(client, auth_headers, db):
    """Get report detail"""
    _, _, report = _create_task_with_report(client, auth_headers, db)

    resp = client.get(f"/api/v1/reports/{report.id}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["id"] == report.id
    assert data["total_cases"] >= 0


def test_report_not_found(client, auth_headers):
    """Get nonexistent report returns 404"""
    resp = client.get("/api/v1/reports/9999", headers=auth_headers)
    assert resp.status_code == 404


def test_export_html(client, auth_headers, db):
    """Export report as HTML"""
    _, _, report = _create_task_with_report(client, auth_headers, db)

    resp = client.get(f"/api/v1/reports/{report.id}/export/html", headers=auth_headers)
    assert resp.status_code == 200
    assert "text/html" in resp.headers.get("content-type", "")


def test_export_html_not_found(client, auth_headers):
    """Export nonexistent report returns 404"""
    resp = client.get("/api/v1/reports/9999/export/html", headers=auth_headers)
    assert resp.status_code == 404


def test_list_reports_with_data(client, auth_headers, db):
    """List reports after generating some"""
    _create_task_with_report(client, auth_headers, db)

    resp = client.get("/api/v1/reports", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["total"] >= 1


def test_get_statistics_with_data(client, auth_headers, db):
    """Statistics with report data"""
    _create_task_with_report(client, auth_headers, db)

    resp = client.get("/api/v1/reports/statistics", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert isinstance(data, list)


def test_report_fields(client, auth_headers, db):
    """Verify report fields"""
    _, task_id, report = _create_task_with_report(client, auth_headers, db)

    resp = client.get(f"/api/v1/reports/{report.id}", headers=auth_headers)
    data = resp.json()["data"]
    assert data["task_id"] == task_id
    assert "total_cases" in data
    assert "passed_cases" in data
    assert "failed_cases" in data
    assert "duration_seconds" in data
    assert "html_path" in data
