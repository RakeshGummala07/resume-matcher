"""
Utility for saving uploaded files to disk.
"""
import uuid
from pathlib import Path

import aiofiles

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


async def save_upload(file_bytes: bytes, original_filename: str, subfolder: str = "") -> Path:
    """
    Persist uploaded bytes to the uploads directory.

    Args:
        file_bytes: Raw file content.
        original_filename: Original name of the uploaded file.
        subfolder: Optional subfolder inside uploads/.

    Returns:
        Absolute path where the file was saved.
    """
    ext = Path(original_filename).suffix.lower()
    unique_name = f"{uuid.uuid4().hex}{ext}"

    target_dir: Path = settings.UPLOAD_DIR / subfolder if subfolder else settings.UPLOAD_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    file_path = target_dir / unique_name

    async with aiofiles.open(file_path, "wb") as f:
        await f.write(file_bytes)

    logger.info("Saved upload: %s -> %s", original_filename, file_path)
    return file_path
