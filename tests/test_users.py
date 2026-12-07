
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_user_profile_requires_authentication():
    response = client.get("/api/v1/users/me")

    assert response.status_code == 401


def test_user_profile_with_invalid_token():
    response = client.get(
        "/api/v1/users/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401
