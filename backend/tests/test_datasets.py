"""Dataset module tests"""
import io


def test_list_datasets_empty(client, auth_headers):
    """Empty dataset list"""
    resp = client.get("/api/v1/datasets", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["items"] == []
    assert data["total"] == 0


def test_create_dataset(client, auth_headers):
    """Create a dataset via JSON body"""
    resp = client.post("/api/v1/datasets", json={
        "name": "test-dataset",
        "type": "text"
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["code"] == 0
    data = resp.json()["data"]
    assert data["name"] == "test-dataset"
    assert data["type"] == "text"
    assert "id" in data


def test_create_dataset_image_type(client, auth_headers):
    """Create image type dataset"""
    resp = client.post("/api/v1/datasets", json={
        "name": "image-dataset",
        "type": "image"
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["type"] == "image"


def test_get_dataset_detail(client, auth_headers):
    """Get dataset detail"""
    # Create first
    create_resp = client.post("/api/v1/datasets", json={
        "name": "detail-test",
        "type": "text"
    }, headers=auth_headers)
    ds_id = create_resp.json()["data"]["id"]

    resp = client.get(f"/api/v1/datasets/{ds_id}", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["id"] == ds_id
    assert data["name"] == "detail-test"


def test_get_dataset_not_found(client, auth_headers):
    """Get nonexistent dataset returns 404"""
    resp = client.get("/api/v1/datasets/9999", headers=auth_headers)
    assert resp.status_code == 404


def test_update_dataset(client, auth_headers):
    """Update dataset name"""
    create_resp = client.post("/api/v1/datasets", json={
        "name": "old-name",
        "type": "text"
    }, headers=auth_headers)
    ds_id = create_resp.json()["data"]["id"]

    resp = client.put(f"/api/v1/datasets/{ds_id}", json={
        "name": "new-name"
    }, headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["name"] == "new-name"


def test_delete_dataset(client, auth_headers):
    """Delete dataset"""
    create_resp = client.post("/api/v1/datasets", json={
        "name": "to-delete",
        "type": "text"
    }, headers=auth_headers)
    ds_id = create_resp.json()["data"]["id"]

    resp = client.delete(f"/api/v1/datasets/{ds_id}", headers=auth_headers)
    assert resp.status_code == 200

    # Verify deleted
    resp = client.get(f"/api/v1/datasets/{ds_id}", headers=auth_headers)
    assert resp.status_code == 404


def test_create_version_and_list(client, auth_headers):
    """Create a version with file upload and list versions"""
    create_resp = client.post("/api/v1/datasets", json={
        "name": "versioned-ds",
        "type": "text"
    }, headers=auth_headers)
    ds_id = create_resp.json()["data"]["id"]

    # Upload version
    file_content = b"line1\nline2\nline3"
    resp = client.post(
        f"/api/v1/datasets/{ds_id}/versions",
        data={"change_log": "initial upload"},
        files={"file": ("test.txt", io.BytesIO(file_content), "text/plain")},
        headers=auth_headers
    )
    assert resp.status_code == 200
    assert resp.json()["code"] == 0
    ver_data = resp.json()["data"]
    assert ver_data["version"] == 1
    assert ver_data["dataset_id"] == ds_id

    # List versions
    resp = client.get(f"/api/v1/datasets/{ds_id}/versions", headers=auth_headers)
    assert resp.status_code == 200
    versions = resp.json()["data"]
    assert len(versions) == 1
    assert versions[0]["version"] == 1


def test_create_multiple_versions(client, auth_headers):
    """Version number increments"""
    create_resp = client.post("/api/v1/datasets", json={
        "name": "multi-ver",
        "type": "text"
    }, headers=auth_headers)
    ds_id = create_resp.json()["data"]["id"]

    for i in range(3):
        resp = client.post(
            f"/api/v1/datasets/{ds_id}/versions",
            data={"change_log": f"version {i+1}"},
            files={"file": (f"v{i+1}.txt", io.BytesIO(f"content v{i+1}".encode()), "text/plain")},
            headers=auth_headers
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["version"] == i + 1


def test_dataset_preview(client, auth_headers):
    """Preview dataset content"""
    create_resp = client.post("/api/v1/datasets", json={
        "name": "preview-ds",
        "type": "text"
    }, headers=auth_headers)
    ds_id = create_resp.json()["data"]["id"]

    # Upload content
    content = b"hello\nworld\nfoo\n"
    client.post(
        f"/api/v1/datasets/{ds_id}/versions",
        data={"change_log": "test"},
        files={"file": ("data.txt", io.BytesIO(content), "text/plain")},
        headers=auth_headers
    )

    resp = client.get(f"/api/v1/datasets/{ds_id}/preview?lines=2", headers=auth_headers)
    assert resp.status_code == 200
    preview = resp.json()["data"]["content"]
    assert "hello" in preview


def test_dataset_preview_empty(client, auth_headers):
    """Preview dataset with no versions returns empty"""
    create_resp = client.post("/api/v1/datasets", json={
        "name": "empty-ds",
        "type": "text"
    }, headers=auth_headers)
    ds_id = create_resp.json()["data"]["id"]

    resp = client.get(f"/api/v1/datasets/{ds_id}/preview", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["content"] == ""


def test_list_datasets_pagination(client, auth_headers):
    """List datasets with pagination"""
    for i in range(3):
        client.post("/api/v1/datasets", json={
            "name": f"ds-{i}",
            "type": "text"
        }, headers=auth_headers)

    resp = client.get("/api/v1/datasets?page=1&page_size=2", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data["items"]) == 2
    assert data["total"] == 3


def test_list_datasets_filter_by_name(client, auth_headers):
    """Filter datasets by name"""
    client.post("/api/v1/datasets", json={"name": "alpha", "type": "text"}, headers=auth_headers)
    client.post("/api/v1/datasets", json={"name": "beta", "type": "text"}, headers=auth_headers)

    resp = client.get("/api/v1/datasets?name=alpha", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["total"] == 1
    assert data["items"][0]["name"] == "alpha"
