
from io import BytesIO

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def create_authenticated_user():
    """Create a unique test user and return an access token."""
    import uuid

    unique_id = uuid.uuid4().hex[:12]

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"docuser_{unique_id}",
            "email": f"docuser_{unique_id}@example.com",
            "password": "TestPassword@123"
        }
    )

    assert response.status_code == 201

    login_response = client.post(
        "/api/v1/auth/login",
        data={
            "username": f"docuser_{unique_id}@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    return login_response.json()["access_token"]


def test_document_list_requires_authentication():
    response = client.get("/api/v1/documents/")
    assert response.status_code == 401


def test_document_upload_requires_authentication():
    response = client.post("/api/v1/documents/upload")
    assert response.status_code == 401


def test_document_processing_requires_authentication():
    response = client.post("/api/v1/documents/999/process")
    assert response.status_code == 401


def test_document_deletion_requires_authentication():
    response = client.delete("/api/v1/documents/999")
    assert response.status_code == 401


def test_upload_rejects_unsupported_file_extension():
    token = create_authenticated_user()

    response = client.post(
        "/api/v1/documents/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={
            "file": (
                "malware.exe",
                b"fake executable content",
                "application/octet-stream"
            )
        }
    )

    assert response.status_code == 400


def test_upload_rejects_fake_pdf():
    token = create_authenticated_user()

    response = client.post(
        "/api/v1/documents/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={
            "file": (
                "fake.pdf",
                b"This is not a PDF file",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400
    assert "does not match" in response.json()["detail"]


def test_upload_rejects_empty_file():
    token = create_authenticated_user()

    response = client.post(
        "/api/v1/documents/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={
            "file": (
                "empty.pdf",
                b"",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400


def test_upload_rejects_file_larger_than_10_mb():
    token = create_authenticated_user()

    oversized_content = (
        b"%PDF-" + b"A" * (10 * 1024 * 1024)
    )

    response = client.post(
        "/api/v1/documents/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={
            "file": (
                "large.pdf",
                BytesIO(oversized_content),
                "application/pdf"
            )
        }
    )

    assert response.status_code == 413
