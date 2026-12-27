
import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException
)
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.filename import safe_upload_filename
from app.db.database import get_db
from app.models.user import User
from app.models.document import Document
from app.services.voice_processing import transcribe_audio
from app.services.rag_service import answer_question


router = APIRouter()

AUDIO_DIR = Path("audio_uploads")
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_AUDIO_TYPES = {
    ".wav",
    ".mp3",
    ".m4a",
    ".ogg",
    ".webm"
}

# Maximum audio upload size: 25 MB
MAX_AUDIO_SIZE = 25 * 1024 * 1024

# Basic audio file signature validation
AUDIO_SIGNATURES = {
    ".wav": lambda data: (
        len(data) >= 12
        and data.startswith(b"RIFF")
        and data[8:12] == b"WAVE"
    ),
    ".mp3": lambda data: (
        data.startswith(b"ID3")
        or (
            len(data) >= 2
            and data[0] == 0xFF
            and (data[1] & 0xE0) == 0xE0
        )
    ),
    ".m4a": lambda data: (
        len(data) >= 8
        and data[4:8] == b"ftyp"
    ),
    ".ogg": lambda data: data.startswith(b"OggS"),
    ".webm": lambda data: data.startswith(
        b"\x1a\x45\xdf\xa3"
    )
}


async def save_audio_file(file: UploadFile) -> Path:
    safe_filename = safe_upload_filename(file.filename)
    extension = Path(safe_filename).suffix.lower()

    if not safe_filename or extension not in ALLOWED_AUDIO_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format."
        )

    file_path = AUDIO_DIR / f"{uuid.uuid4()}{extension}"

    try:
        total_size = 0

        with open(file_path, "wb") as buffer:
            first_chunk = await file.read(1024 * 1024)

            if not first_chunk:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded audio file is empty."
                )

            if not AUDIO_SIGNATURES[extension](first_chunk):
                raise HTTPException(
                    status_code=400,
                    detail="Audio content does not match its extension."
                )

            total_size += len(first_chunk)

            if total_size > MAX_AUDIO_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="Audio file exceeds the 25 MB upload limit."
                )

            buffer.write(first_chunk)

            while chunk := await file.read(1024 * 1024):
                total_size += len(chunk)

                if total_size > MAX_AUDIO_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="Audio file exceeds the 25 MB upload limit."
                    )

                buffer.write(chunk)

        return file_path

    except HTTPException:
        if file_path.exists():
            file_path.unlink()
        raise

    except Exception:
        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Audio upload failed."
        )


@router.post("/transcribe")
async def transcribe_voice(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    file_path = None

    try:
        file_path = await save_audio_file(file)

        result = transcribe_audio(str(file_path))

        return {
            "message": "Audio transcribed successfully!",
            "user_id": current_user.id,
            "filename": safe_upload_filename(file.filename),
            "transcription": result["transcription"],
            "language": result["language"],
            "language_probability": result["language_probability"]
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail="Audio transcription service is unavailable."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Audio transcription failed."
        )

    finally:
        if file_path and file_path.exists():
            file_path.unlink()

        await file.close()


@router.post("/chat")
async def voice_chat(
    file: UploadFile = File(...),
    document_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    file_path = None

    try:
        if document_id is not None:
            document = (
                db.query(Document)
                .filter(
                    Document.id == document_id,
                    Document.user_id == current_user.id
                )
                .first()
            )

            if not document:
                raise HTTPException(
                    status_code=404,
                    detail="Document not found."
                )

            if document.status != "processed":
                raise HTTPException(
                    status_code=400,
                    detail="Please process the document first."
                )

        file_path = await save_audio_file(file)

        transcription_result = transcribe_audio(str(file_path))

        question = transcription_result["transcription"]

        ai_result = answer_question(
            question=question,
            user_id=current_user.id,
            document_id=document_id
        )

        return {
            "message": "Voice chat completed successfully!",
            "transcription": question,
            "language": transcription_result["language"],
            "answer": ai_result["answer"],
            "sources": ai_result["sources"]
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail="Voice chat service is unavailable."
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Voice chat failed."
        )

    finally:
        if file_path and file_path.exists():
            file_path.unlink()

        await file.close()
