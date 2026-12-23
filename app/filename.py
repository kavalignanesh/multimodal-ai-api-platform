"""Small path-safety helpers for uploaded file names."""

from pathlib import PurePosixPath


def safe_upload_filename(filename: str | None) -> str:
    """Return only the final name from a client-supplied path."""
    normalized = (filename or "").replace("\\", "/")
    return PurePosixPath(normalized).name
