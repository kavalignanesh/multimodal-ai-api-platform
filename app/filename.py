"""Small path-safety helpers for uploaded file names."""

from pathlib import PurePosixPath


def safe_upload_filename(filename: str | None) -> str:
    """Return only the final name from a client-supplied path."""
    normalized = (filename or "").replace("\\", "/")
    leaf = PurePosixPath(normalized).name
    leaf = "".join(character for character in leaf if character.isprintable()).strip()
    leaf = leaf.rstrip(" .")
    return "" if leaf in {".", ".."} else leaf
