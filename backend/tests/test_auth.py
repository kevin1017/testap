"""Auth module tests"""


def test_health_check(client):
    """Health check endpoint"""
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["code"] == 0
    assert data["data"]["status"] == "healthy"


def test_login_success(client):
    """Successful login with default admin"""
    resp = client.post("/api/v1/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    """Wrong password returns 401"""
    resp = client.post("/api/v1/auth/login", json={
        "username": "admin",
        "password": "wrong"
    })
    assert resp.status_code == 401


def test_login_nonexistent_user(client):
    """Nonexistent user returns 401"""
    resp = client.post("/api/v1/auth/login", json={
        "username": "nonexistent",
        "password": "password"
    })
    assert resp.status_code == 401


def test_login_missing_fields(client):
    """Missing required fields returns 422"""
    resp = client.post("/api/v1/auth/login", json={"username": "admin"})
    assert resp.status_code == 422


def test_get_current_user(client, auth_headers):
    """Get current user info"""
    resp = client.get("/api/v1/auth/me", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["username"] == "admin"
    assert data["role"] == "admin"


def test_access_without_token(client):
    """Access protected endpoint without token returns 401"""
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_access_with_invalid_token(client):
    """Access with invalid token returns 401"""
    resp = client.get("/api/v1/auth/me", headers={
        "Authorization": "Bearer invalid-token"
    })
    assert resp.status_code == 401


def test_register_new_user(client, auth_headers):
    """Admin can register new users"""
    resp = client.post("/api/v1/auth/register", json={
        "username": "testuser",
        "password": "testpass",
        "role": "user"
    }, headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["username"] == "testuser"
    assert data["role"] == "user"


def test_register_duplicate_user(client, auth_headers):
    """Registering duplicate username returns 400"""
    # admin already exists
    resp = client.post("/api/v1/auth/register", json={
        "username": "admin",
        "password": "newpass",
        "role": "user"
    }, headers=auth_headers)
    assert resp.status_code == 400


def test_register_without_admin(client):
    """Non-admin cannot register users"""
    # First register a normal user
    login_resp = client.post("/api/v1/auth/login", json={
        "username": "admin",
        "password": "admin123"
    })
    token = login_resp.json()["data"]["access_token"]

    # Register a normal user
    client.post("/api/v1/auth/register", json={
        "username": "normaluser",
        "password": "pass123",
        "role": "user"
    }, headers={"Authorization": f"Bearer {token}"})

    # Login as normal user
    login_resp = client.post("/api/v1/auth/login", json={
        "username": "normaluser",
        "password": "pass123"
    })
    normal_token = login_resp.json()["data"]["access_token"]

    # Try to register - should fail with 403
    resp = client.post("/api/v1/auth/register", json={
        "username": "another",
        "password": "pass",
        "role": "user"
    }, headers={"Authorization": f"Bearer {normal_token}"})
    assert resp.status_code == 403
