import os
import uuid
import shutil
import logging
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from auth import get_current_active_user
from models import User

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/upload", tags=["upload"])

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# Max file size: 5MB
MAX_FILE_SIZE = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

# Magic bytes for image validation
MAGIC_BYTES = {
    "png": b"\x89PNG\r\n\x1a\n",
    "jpg": b"\xff\xd8\xff",
    "jpeg": b"\xff\xd8\xff",
}


def _validate_image_content(content: bytes, ext: str) -> bool:
    """Verify file content matches declared extension using magic bytes."""
    expected = MAGIC_BYTES.get(ext)
    if not expected:
        return False
    return content[:len(expected)] == expected


@router.post("/")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """Uploads a screenshot image to local storage and returns its URL."""
    # Check extension
    ext = file.filename.split(".")[-1].lower() if file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PNG and JPG files are allowed.")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File size exceeds 5MB limit.")

    # Magic bytes validation — detect actual file type
    if not _validate_image_content(content, ext):
        logger.warning(
            "File upload rejected: user=%d filename=%s — magic bytes mismatch",
            current_user.id, file.filename,
        )
        raise HTTPException(
            status_code=400,
            detail="File content does not match its extension. Only real image files are accepted.",
        )

    file_id = str(uuid.uuid4())
    safe_filename = f"{file_id}.{ext}"
    file_path = os.path.join(UPLOAD_DIR, safe_filename)

    with open(file_path, "wb") as f:
        f.write(content)

    return {"url": f"/uploads/{safe_filename}"}

