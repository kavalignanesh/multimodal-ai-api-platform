
import uuid
from io import BytesIO

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def create_authenticated_user():
    """Create a unique test user and return an access token."""
    unique_id = uuid.uuid4().hex[:12]

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": f"voiceuser_{unique_id}",
            "email": f"voiceuser_{unique_id}@example.com",
            "password": "TestPassword@123"
        }
    )

    assert response.status_code == 201

    login_response = client.post(
        "/api/v1/auth/login",
        data={
            "username": f"voiceuser_{unique_id}@example.com",
            "password": "TestPassword@123"
        }
    )

    assert login_response.status_code == 200

    return login_response.json()["access_token"]


def test_voice_transcription_requires_authentication():
    response = client.post("/api/v1/voice/transcribe")
    assert response.status_code == 401


def test_voice_chat_requires_authentication():
    response = client.post("/api/v1/voice/chat")
    assert response.status_code == 401


def test_voice_transcription_rejects_invalid_token():
    response = client.post(
        "/api/v1/voice/transcribe",
        headers={"Authorization": "Bearer invalid-token"}
    )
    assert response.status_code == 401


def test_voice_upload_rejects_unsupported_extension():
    token = create_authenticated_user()

    response = client.post(
        "/api/v1/voice/transcribe",
        headers={"Authorization": f"Bearer {token}"},
        files={
            "file": (
                "document.pdf",
                b"%PDF-1.4",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported audio format."


def test_voice_upload_rejects_fake_audio():
    token = create_authenticated_user()

    response = client.post(
        "/api/v1/voice/transcribe",
        headers={"Authorization": f"Bearer {token}"},
        files={
            "file": (
                "fake.wav",
                b"This is not a WAV audio file",
                "audio/wav"
            )
        }
    )

    assert response.status_code == 400
    assert "does not match" in response.json()["detail"]


def test_voice_upload_rejects_empty_file():
    token = create_authenticated_user()

    response = client.post(
        "/api/v1/voice/transcribe",
        headers={"Authorization": f"Bearer {token}"},
        files={
            "file": (
                "empty.wav",
                b"",
                "audio/wav"
            )
        }
    )

    assert response.status_code == 400


def test_voice_upload_rejects_file_larger_than_25_mb():
    token = create_authenticated_user()

    wav_header = (
        b"RIFF"
        + b"\x00\x00\x00\x00"
        + b"WAVE"
    )

    oversized_content = (
        wav_header + b"\x00" * (25 * 1024 * 1024)
    )

    response = client.post(
        "/api/v1/voice/transcribe",
        headers={"Authorization": f"Bearer {token}"},
        files={
            "file": (
                "large.wav",
                BytesIO(oversized_content),
                "audio/wav"
            )
        }
    )

    assert response.status_code == 413
