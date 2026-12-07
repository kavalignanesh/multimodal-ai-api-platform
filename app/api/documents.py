
import os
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

from app.db.database import get_db
from app.models.document import Document
from app.models.user import User
from app.core.security import get_current_user
from app.services.document_processing import process_document
from app.services.vector_store import (
    store_document_chunks,
    delete_document_chunks
)

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}

# Maximum document upload size: 10 MB
MAX_UPLOAD_SIZE = 10 * 1024 * 1024

# File signatures used to verify actual file content
FILE_SIGNATURES = {
    ".pdf": lambda data: data.startswith(b"%PDF-"),
    ".png": lambda data: data.startswith(
        b"\x89PNG\r\n\x1a\n"
    ),
    ".jpg": lambda data: data.startswith(b"\xff\xd8\xff"),
    ".jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
}


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    original_filename = (file.filename or "").replace("\\", "/")
    safe_filename = Path(original_filename).name
    extension = Path(safe_filename).suffix.lower()

    if not safe_filename or extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, PNG, JPG and JPEG files are allowed."
        )

    unique_filename = f"{uuid.uuid4()}{extension}"
    file_path = UPLOAD_DIR / unique_filename

    try:
        total_size = 0

        with open(file_path, "wb") as buffer:
            first_chunk = await file.read(1024 * 1024)

            if not first_chunk:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty."
                )

            if not FILE_SIGNATURES[extension](first_chunk):
                raise HTTPException(
                    status_code=400,
                    detail="File content does not match its extension."
                )

            total_size += len(first_chunk)

            if total_size > MAX_UPLOAD_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="File size exceeds the 10 MB upload limit."
                )

            buffer.write(first_chunk)

            while chunk := await file.read(1024 * 1024):
                total_size += len(chunk)

                if total_size > MAX_UPLOAD_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File size exceeds the 10 MB upload limit."
                    )

                buffer.write(chunk)

        document = Document(
            user_id=current_user.id,
            filename=safe_filename,
            file_path=str(file_path),
            file_type=extension.lstrip("."),
            status="uploaded"
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return {
            "message": "Document uploaded successfully!",
            "document_id": document.id,
            "filename": document.filename,
            "file_size_bytes": total_size,
            "status": document.status
        }

    except HTTPException:
        db.rollback()
        if file_path.exists():
            file_path.unlink()
        raise

    except Exception:
        db.rollback()

        if file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail="Document upload failed."
        )

    finally:
        await file.close()


@router.get("/")
def list_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    documents = (
        db.query(Document)
        .filter(Document.user_id == current_user.id)
        .order_by(Document.created_at.desc())
        .all()
    )

    return [
        {
            "id": document.id,
            "filename": document.filename,
            "file_type": document.file_type,
            "status": document.status,
            "created_at": document.created_at
        }
        for document in documents
    ]


@router.post("/{document_id}/process")
def process_document_endpoint(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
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

    try:
        result = process_document(document.file_path)

        storage_result = store_document_chunks(
            document_id=document.id,
            user_id=current_user.id,
            filename=document.filename,
            chunks=result["chunks"]
        )

        document.status = "processed"
        db.commit()

        return {
            "message": "Document processed successfully!",
            "document_id": document.id,
            "filename": document.filename,
            "total_characters": result["total_characters"],
            "total_chunks": storage_result["stored_chunks"],
            "status": document.status
        }

    except (ValueError, FileNotFoundError) as error:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(error))

    except RuntimeError as error:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(error))

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Document processing failed."
        )


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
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

    try:
        delete_document_chunks(document_id)

        file_path = Path(document.file_path)

        if file_path.exists():
            file_path.unlink()

        db.delete(document)
        db.commit()

        return {
            "message": "Document and its vectors deleted successfully!",
            "document_id": document_id
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Document deletion failed."
        )
