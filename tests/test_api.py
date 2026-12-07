
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "Running successfully"


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_authentication_required_for_documents():
    response = client.get("/api/v1/documents/")

    assert response.status_code == 401


def test_authentication_required_for_chat():
    response = client.post(
        "/api/v1/chat/query",
        json={
            "question": "Test question",
            "document_id": None
        }
    )

    assert response.status_code == 401


def test_authentication_required_for_voice():
    response = client.post("/api/v1/voice/transcribe")

    assert response.status_code == 401
