"""
Prediction logging service: persists every match result to a JSONL log file.
"""
import json
import datetime
from pathlib import Path

import aiofiles

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

PREDICTION_LOG: Path = settings.LOG_DIR / "predictions.jsonl"


async def log_prediction(
    resume_path: str,
    job_path: str,
    match_score: float,
    matching_skills: list[str],
    missing_skills: list[str],
    suggestions: list[str],
) -> None:
    """
    Append a prediction record to the JSONL prediction log.

    Args:
        resume_path: Saved path of the resume file.
        job_path: Saved path of the job description file.
        match_score: Computed cosine similarity percentage.
        matching_skills: Skills found in both documents.
        missing_skills: Skills required but missing from resume.
        suggestions: Generated suggestions list.
    """
    record = {
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "resume_file": resume_path,
        "job_file": job_path,
        "match_score": match_score,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "suggestions": suggestions,
    }

    try:
        async with aiofiles.open(PREDICTION_LOG, "a", encoding="utf-8") as f:
            await f.write(json.dumps(record) + "\n")
        logger.debug("Prediction logged to %s", PREDICTION_LOG)
    except OSError as exc:
        logger.error("Failed to write prediction log: %s", exc)
