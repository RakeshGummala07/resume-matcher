"""
Integration tests for the FastAPI endpoints using TestClient.
"""
import io
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# ── Helpers ────────────────────────────────────────────────────────────────────

def _make_text_docx_bytes(text: str) -> bytes:
    """
    Create minimal DOCX bytes containing the given text.
    Requires python-docx to be installed.
    """
    from docx import Document
    doc = Document()
    doc.add_paragraph(text)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


RESUME_TEXT = (
    "John Doe — Senior Software Engineer\n"
    "Skills: Python, SQL, Docker, Machine Learning, FastAPI, TensorFlow\n"
    "Experience: 6 years building scalable data pipelines and REST APIs.\n"
    "Education: B.Sc. Computer Science, MIT."
)

JOB_TEXT = (
    "We are looking for a Senior Python Engineer.\n"
    "Requirements: Python, SQL, Kubernetes, Terraform, Docker, Machine Learning.\n"
    "Nice to have: AWS, Kafka, FastAPI.\n"
    "3+ years of experience with distributed systems."
)


class TestHealthEndpoint:
    def test_health_returns_ok(self):
        response = client.get("/health")
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "ok"
        assert "version" in body


class TestMatchEndpoint:
    def test_match_with_docx_files(self):
        resume_bytes = _make_text_docx_bytes(RESUME_TEXT)
        job_bytes = _make_text_docx_bytes(JOB_TEXT)

        response = client.post(
            "/api/v1/match",
            files={
                "resume": ("resume.docx", resume_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
                "job_description": ("job.docx", job_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
            },
        )

        assert response.status_code == 200
        body = response.json()

        assert "match_score" in body
        assert 0.0 <= body["match_score"] <= 100.0
        assert isinstance(body["matching_skills"], list)
        assert isinstance(body["missing_skills"], list)
        assert isinstance(body["suggestions"], list)
        assert len(body["suggestions"]) > 0
        assert "resume_file" in body
        assert "job_file" in body

    def test_match_skills_are_sensible(self):
        resume_bytes = _make_text_docx_bytes(RESUME_TEXT)
        job_bytes = _make_text_docx_bytes(JOB_TEXT)

        response = client.post(
            "/api/v1/match",
            files={
                "resume": ("resume.docx", resume_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
                "job_description": ("job.docx", job_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
            },
        )

        body = response.json()
        # Python and Docker are in both; Kubernetes is only in the job
        assert "python" in body["matching_skills"]
        assert "kubernetes" in body["missing_skills"]

    def test_unsupported_file_type_returns_415(self):
        bad_bytes = b"not a real file"
        response = client.post(
            "/api/v1/match",
            files={
                "resume": ("resume.txt", bad_bytes, "text/plain"),
                "job_description": ("job.txt", bad_bytes, "text/plain"),
            },
        )
        assert response.status_code == 415

    def test_missing_file_returns_422(self):
        resume_bytes = _make_text_docx_bytes(RESUME_TEXT)
        response = client.post(
            "/api/v1/match",
            files={
                "resume": ("resume.docx", resume_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
                # job_description deliberately omitted
            },
        )
        assert response.status_code == 422
