def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_register(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newuser@test.com",
            "username": "newuser",
            "password": "Password123!",
            "full_name": "New User",
        },
    )
    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["data"]["email"] == "newuser@test.com"


def test_register_duplicate_email(client, buyer_user):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "buyer@test.com",
            "username": "another",
            "password": "Password123!",
        },
    )
    assert response.status_code == 400


def test_login(client, buyer_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "buyer@test.com", "password": "Buyer123!"},
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert "access_token" in data
    assert "refresh_token" in data


def test_login_invalid_credentials(client, buyer_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "buyer@test.com", "password": "wrong"},
    )
    assert response.status_code == 401


def test_refresh_token(client, buyer_user):
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "buyer@test.com", "password": "Buyer123!"},
    )
    refresh_token = login.json()["data"]["refresh_token"]
    response = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert response.status_code == 200
    assert "access_token" in response.json()["data"]


def test_get_me(client, buyer_user):
    from tests.conftest import get_auth_header
    headers = get_auth_header(client, "buyer@test.com", "Buyer123!")
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["data"]["username"] == "buyer_test"
