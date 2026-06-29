"""
Unit tests for file parsing utilities.
"""
import io
import pytest
from fastapi import HTTPException

from app.utils.file_parser import extract_text_from_docx, extract_text


class TestExtractTextFromDocx:
    def _make_docx_bytes(self, text: str) -> bytes:
        from docx import Document
        doc = Document()
        doc.add_paragraph(text)
        buf = io.BytesIO()
        doc.save(buf)
        return buf.getvalue()

    def test_extracts_text(self):
        content = "Hello, this is a test document."
        docx_bytes = self._make_docx_bytes(content)
        result = extract_text_from_docx(docx_bytes)
        assert "Hello" in result
        assert "test document" in result

    def test_raises_on_empty_document(self):
        docx_bytes = self._make_docx_bytes("")
        with pytest.raises(HTTPException) as exc_info:
            extract_text_from_docx(docx_bytes)
        assert exc_info.value.status_code == 422

    def test_raises_on_invalid_bytes(self):
        with pytest.raises(HTTPException):
            extract_text_from_docx(b"this is not a docx file")


class TestExtractText:
    def _make_docx_bytes(self, text: str) -> bytes:
        from docx import Document
        doc = Document()
        doc.add_paragraph(text)
        buf = io.BytesIO()
        doc.save(buf)
        return buf.getvalue()

    def test_dispatches_docx(self):
        docx_bytes = self._make_docx_bytes("Python engineer resume")
        result = extract_text(docx_bytes, "resume.docx")
        assert "Python" in result

    def test_unsupported_extension_raises_415(self):
        with pytest.raises(HTTPException) as exc_info:
            extract_text(b"data", "resume.txt")
        assert exc_info.value.status_code == 415
