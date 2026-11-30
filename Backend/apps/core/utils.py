"""Small shared utilities without application-specific dependencies."""

import hashlib
from datetime import UTC, datetime
from typing import BinaryIO


def utcnow() -> datetime:
    """Return the current timezone-aware UTC datetime."""
    return datetime.now(UTC)


def sha256_file(file_obj: BinaryIO) -> str:
    """Hash a file-like object without changing its current position."""
    position = file_obj.tell() if file_obj.seekable() else None
    digest = hashlib.sha256()
    try:
        while chunk := file_obj.read(1024 * 1024):
            digest.update(chunk)
    finally:
        if position is not None:
            file_obj.seek(position)
    return digest.hexdigest()


def truncate(text: str, length: int) -> str:
    """Return at most ``length`` leading characters."""
    if length < 0:
        raise ValueError("length must be non-negative.")
    return text[:length]
