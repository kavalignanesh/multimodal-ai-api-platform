
from uuid import uuid4

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_user_registration():
    unique_id = uuid4().hex[:12]

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"testuser_{unique_id}",
            "email": f"test_{unique_id}@example.com",
            "password": "TestPassword@123"
        }
    )

    assert response.status_code == 201
    assert response.json()["username"] == f"testuser_{unique_id}"


def test_duplicate_registration():
    unique_id = uuid4().hex[:12]

    user_data = {
        "username": f"duplicate_{unique_id}",
        "email": f"duplicate_{unique_id}@example.com",
        "password": "TestPassword@123"
    }

    first_response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    assert second_response.status_code == 409


def test_login_with_invalid_credentials():
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "wrong@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_registration_with_invalid_email():
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "invalid_email_user",
            "email": "not-an-email",
            "password": "TestPassword@123"
        }
    )

    assert response.status_code == 422
