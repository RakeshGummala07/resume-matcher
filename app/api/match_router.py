"""
API router: /api/v1/match
"""
from pathlib import Path

from fastapi import APIRouter, File, UploadFile, HTTPException, status

from app.config import settings
from app.models.matching_engine import MatchingEngine
from app.schemas.match_schema import MatchResponse
from app.services.prediction_logger import log_prediction
from app.utils.file_parser import extract_text
from app.utils.file_saver import save_upload
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1", tags=["Matching"])

_engine = MatchingEngine()

MAX_BYTES = settings.MAX_FILE_SIZE_MB * 1024 * 1024


def _validate_file(upload: UploadFile) -> None:
    """Raise HTTPException if the file type is not allowed."""
    ext = Path(upload.filename or "").suffix.lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=(
                f"File '{upload.filename}' has unsupported type '{ext}'. "
                f"Accepted: {settings.ALLOWED_EXTENSIONS}"
            ),
        )


@router.post(
    "/match",
    response_model=MatchResponse,
    summary="Match a resume against a job description",
    response_description="Match score, skill analysis, and improvement suggestions.",
)
async def match_resume(
    resume: UploadFile = File(..., description="Resume file (.pdf or .docx)"),
    job_description: UploadFile = File(..., description="Job description file (.pdf or .docx)"),
) -> MatchResponse:
    """
    Upload a **resume** and a **job description**, and receive:

    - **match_score**: TF-IDF cosine similarity (0–100 %)
    - **matching_skills**: skills present in both documents
    - **missing_skills**: skills required but absent from the resume
    - **suggestions**: actionable recommendations to improve alignment
    """
    # --- Validate file types ---
    _validate_file(resume)
    _validate_file(job_description)

    # --- Read bytes ---
    resume_bytes = await resume.read()
    job_bytes = await job_description.read()

    if len(resume_bytes) > MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Resume file exceeds {settings.MAX_FILE_SIZE_MB} MB limit.",
        )
    if len(job_bytes) > MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Job description file exceeds {settings.MAX_FILE_SIZE_MB} MB limit.",
        )

    # --- Save to disk ---
    resume_path = await save_upload(resume_bytes, resume.filename or "resume", subfolder="resumes")
    job_path = await save_upload(job_bytes, job_description.filename or "job", subfolder="jobs")

    # --- Extract text ---
    resume_text = extract_text(resume_bytes, resume.filename or "resume.pdf")
    job_text = extract_text(job_bytes, job_description.filename or "job.pdf")

    # --- Run matching pipeline ---
    result = _engine.run(resume_text, job_text)

    # --- Log prediction asynchronously ---
    await log_prediction(
        resume_path=str(resume_path),
        job_path=str(job_path),
        match_score=result.match_score,
        matching_skills=result.matching_skills,
        missing_skills=result.missing_skills,
        suggestions=result.suggestions,
    )

    return MatchResponse(
        match_score=result.match_score,
        matching_skills=result.matching_skills,
        missing_skills=result.missing_skills,
        suggestions=result.suggestions,
        resume_file=str(resume_path),
        job_file=str(job_path),
    )
