"""Security utilities: rate limiting, file validation."""

from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import UploadFile, HTTPException, status

ALLOWED_EXTENSIONS = {".csv", ".xlsx"}
ALLOWED_CONTENT_TYPES = {
    "text/csv",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/vnd.ms-excel",
    "application/octet-stream",  # fallback for some browsers
}

# Per-IP rate limiter (in-memory store — suitable for single-instance deployments)
limiter = Limiter(key_func=get_remote_address)


def validate_file(file: UploadFile, max_size_mb: int) -> None:
    """Validate uploaded file type and size.

    Raises:
        HTTPException: If the file fails validation checks.
    """
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No filename provided.",
        )

    # Extension check
    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid file type '{ext}'. Only .csv and .xlsx files are accepted.",
        )

    # Content-type check (lenient — browsers vary)
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        # Only warn, don't block — content_type is unreliable across browsers
        pass

    # Size check (read content, then seek back)
    file.file.seek(0, 2)  # seek to end
    size_bytes = file.file.tell()
    file.file.seek(0)  # reset for downstream readers

    max_bytes = max_size_mb * 1024 * 1024
    if size_bytes > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large ({size_bytes / 1024 / 1024:.1f}MB). Maximum is {max_size_mb}MB.",
        )
