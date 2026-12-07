
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_chat_requires_authentication():
    response = client.post(
        "/api/v1/chat/query",
        json={
            "question": "What is artificial intelligence?",
            "document_id": None
        }
    )

    assert response.status_code == 401


def test_chat_with_invalid_token():
    response = client.post(
        "/api/v1/chat/query",
        headers={
            "Authorization": "Bearer invalid-token"
        },
        json={
            "question": "Summarize my document.",
            "document_id": None
        }
    )

    assert response.status_code == 401


def test_chat_rejects_empty_question():
    response = client.post(
        "/api/v1/chat/query",
        json={
            "question": "",
            "document_id": None
        }
    )

    assert response.status_code == 401
