"""Machine module tests"""


def test_list_machines_empty(client, auth_headers):
    """Empty machine list"""
    resp = client.get("/api/v1/machines", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["items"] == []
    assert data["total"] == 0


def test_create_machine(client, auth_headers):
    """Create a machine"""
    resp = client.post("/api/v1/machines", json={
        "name": "test-machine",
        "ip": "192.168.1.100",
        "port": 22,
        "tags": ["gpu", "test"],
        "cpu_cores": 8,
        "memory_gb": 16.0,
        "gpu_model": "RTX 3090"
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["code"] == 0
    data = resp.json()["data"]
    assert data["name"] == "test-machine"
    assert data["ip"] == "192.168.1.100"
    assert data["status"] == "offline"
    assert data["tags"] == ["gpu", "test"]


def test_get_machine(client, auth_headers):
    """Get machine detail"""
    create_resp = client.post("/api/v1/machines", json={
        "name": "get-machine",
        "ip": "10.0.0.1",
        "port": 22
    }, headers=auth_headers)
    m_id = create_resp.json()["data"]["id"]

    resp = client.get(f"/api/v1/machines/{m_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["name"] == "get-machine"


def test_get_machine_not_found(client, auth_headers):
    """Get nonexistent machine returns 404"""
    resp = client.get("/api/v1/machines/9999", headers=auth_headers)
    assert resp.status_code == 404


def test_update_machine(client, auth_headers):
    """Update machine fields"""
    create_resp = client.post("/api/v1/machines", json={
        "name": "upd-machine",
        "ip": "10.0.0.2",
        "port": 22
    }, headers=auth_headers)
    m_id = create_resp.json()["data"]["id"]

    resp = client.put(f"/api/v1/machines/{m_id}", json={
        "name": "updated-machine",
        "cpu_cores": 16
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["name"] == "updated-machine"
    assert data["cpu_cores"] == 16


def test_update_machine_status(client, auth_headers):
    """Update machine online/offline status"""
    create_resp = client.post("/api/v1/machines", json={
        "name": "status-machine",
        "ip": "10.0.0.3",
        "port": 22
    }, headers=auth_headers)
    m_id = create_resp.json()["data"]["id"]
    assert create_resp.json()["data"]["status"] == "offline"

    # Set online
    resp = client.put(f"/api/v1/machines/{m_id}/status", json={
        "status": "online"
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "online"

    # Set offline
    resp = client.put(f"/api/v1/machines/{m_id}/status", json={
        "status": "offline"
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "offline"


def test_update_machine_tags(client, auth_headers):
    """Update machine tags"""
    create_resp = client.post("/api/v1/machines", json={
        "name": "tags-machine",
        "ip": "10.0.0.4",
        "port": 22
    }, headers=auth_headers)
    m_id = create_resp.json()["data"]["id"]

    resp = client.put(f"/api/v1/machines/{m_id}/tags", json={
        "tags": ["production", "gpu", "high-mem"]
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["tags"] == ["production", "gpu", "high-mem"]


def test_report_machine_metrics(client, auth_headers):
    """Report machine metrics"""
    create_resp = client.post("/api/v1/machines", json={
        "name": "metrics-machine",
        "ip": "10.0.0.5",
        "port": 22
    }, headers=auth_headers)
    m_id = create_resp.json()["data"]["id"]

    resp = client.post(f"/api/v1/machines/{m_id}/metrics", json={
        "cpu_usage": 45.5,
        "memory_usage": 60.2,
        "gpu_usage": 80.0,
        "io_read": 100.0,
        "io_write": 50.0,
        "net_in": 200.0,
        "net_out": 150.0
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["cpu_usage"] == 45.5
    assert data["memory_usage"] == 60.2
    assert data["machine_id"] == m_id


def test_get_machine_metrics(client, auth_headers):
    """Get machine metrics (may return mock data)"""
    create_resp = client.post("/api/v1/machines", json={
        "name": "getmetrics-machine",
        "ip": "10.0.0.6",
        "port": 22
    }, headers=auth_headers)
    m_id = create_resp.json()["data"]["id"]

    resp = client.get(f"/api/v1/machines/{m_id}/metrics?duration=1h", headers=auth_headers)
    assert resp.status_code == 200
    # Should return a list (either real or mock metrics)
    data = resp.json()["data"]
    assert isinstance(data, list)


def test_delete_machine(client, auth_headers):
    """Delete machine"""
    create_resp = client.post("/api/v1/machines", json={
        "name": "del-machine",
        "ip": "10.0.0.7",
        "port": 22
    }, headers=auth_headers)
    m_id = create_resp.json()["data"]["id"]

    resp = client.delete(f"/api/v1/machines/{m_id}", headers=auth_headers)
    assert resp.status_code == 200

    # Verify deleted
    resp = client.get(f"/api/v1/machines/{m_id}", headers=auth_headers)
    assert resp.status_code == 404


def test_list_machines_pagination(client, auth_headers):
    """Machines pagination"""
    for i in range(3):
        client.post("/api/v1/machines", json={
            "name": f"machine-{i}",
            "ip": f"10.0.0.{i+10}",
            "port": 22
        }, headers=auth_headers)

    resp = client.get("/api/v1/machines?page=1&page_size=2", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data["items"]) == 2
    assert data["total"] == 3


def test_list_machines_filter_by_status(client, auth_headers):
    """Filter machines by status"""
    create_resp = client.post("/api/v1/machines", json={
        "name": "online-m",
        "ip": "10.0.0.20",
        "port": 22
    }, headers=auth_headers)
    m_id = create_resp.json()["data"]["id"]
    client.put(f"/api/v1/machines/{m_id}/status", json={"status": "online"}, headers=auth_headers)

    client.post("/api/v1/machines", json={
        "name": "offline-m",
        "ip": "10.0.0.21",
        "port": 22
    }, headers=auth_headers)

    resp = client.get("/api/v1/machines?status=online", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["total"] == 1
    assert data["items"][0]["name"] == "online-m"
