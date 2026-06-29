"""
Utility functions for extracting text from PDF and DOCX files.
"""
import io
from pathlib import Path

from pdfminer.high_level import extract_text as pdf_extract_text
from pdfminer.pdfparser import PDFSyntaxError
from docx import Document as DocxDocument
from fastapi import HTTPException, status

from app.utils.logger import get_logger

logger = get_logger(__name__)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extract plain text from PDF bytes.

    Args:
        file_bytes: Raw bytes of the PDF file.

    Returns:
        Extracted text string.

    Raises:
        HTTPException: If the PDF is unreadable.
    """
    try:
        text = pdf_extract_text(io.BytesIO(file_bytes))
        if not text or not text.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Could not extract text from PDF. Ensure the file is not scanned/image-only.",
            )
        logger.debug("PDF text extracted successfully (%d chars)", len(text))
        return text
    except PDFSyntaxError as exc:
        logger.error("Invalid PDF file: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid or corrupted PDF file.",
        ) from exc


def extract_text_from_docx(file_bytes: bytes) -> str:
    """
    Extract plain text from DOCX bytes.

    Args:
        file_bytes: Raw bytes of the DOCX file.

    Returns:
        Extracted text string.

    Raises:
        HTTPException: If the DOCX is unreadable.
    """
    try:
        doc = DocxDocument(io.BytesIO(file_bytes))
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        text = "\n".join(paragraphs)
        if not text.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Could not extract text from DOCX. The document may be empty.",
            )
        logger.debug("DOCX text extracted successfully (%d chars)", len(text))
        return text
    except Exception as exc:
        logger.error("Failed to parse DOCX: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Failed to parse DOCX file: {exc}",
        ) from exc


def extract_text(file_bytes: bytes, filename: str) -> str:
    """
    Dispatch text extraction based on file extension.

    Args:
        file_bytes: Raw file bytes.
        filename: Original filename (used to detect extension).

    Returns:
        Extracted text string.

    Raises:
        HTTPException: For unsupported file types or extraction errors.
    """
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext == ".docx":
        return extract_text_from_docx(file_bytes)
    else:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type '{ext}'. Only .pdf and .docx are accepted.",
        )
