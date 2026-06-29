"""
Pydantic schemas for API request validation and response serialization.
"""
from pydantic import BaseModel, Field, field_validator


class MatchResponse(BaseModel):
    """Full response returned by the matching endpoint."""

    match_score: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Cosine similarity score expressed as a percentage (0–100).",
    )
    matching_skills: list[str] = Field(
        default_factory=list,
        description="Skills found in both the resume and job description.",
    )
    missing_skills: list[str] = Field(
        default_factory=list,
        description="Skills required by the job but absent from the resume.",
    )
    suggestions: list[str] = Field(
        default_factory=list,
        description="Actionable recommendations to improve the resume.",
    )
    resume_file: str = Field(..., description="Saved path of the uploaded resume.")
    job_file: str = Field(..., description="Saved path of the uploaded job description.")

    model_config = {"json_schema_extra": {
        "example": {
            "match_score": 72.4,
            "matching_skills": ["python", "machine learning", "sql"],
            "missing_skills": ["kubernetes", "terraform"],
            "suggestions": [
                "Add experience with Kubernetes to strengthen your profile.",
                "Mention Terraform in your Infrastructure section.",
            ],
            "resume_file": "uploads/abc123.pdf",
            "job_file": "uploads/def456.pdf",
        }
    }}


class HealthResponse(BaseModel):
    """Simple health-check schema."""

    status: str
    version: str


class ErrorDetail(BaseModel):
    """Structured error payload."""

    error: str
    detail: str | None = None
