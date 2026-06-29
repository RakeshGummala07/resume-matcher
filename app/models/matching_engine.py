"""
MatchingEngine: high-level orchestrator that wires all services together.
"""
from dataclasses import dataclass

from app.services.nlp_service import preprocess
from app.services.vectorizer_service import compute_similarity
from app.services.skill_matcher import compute_skill_match, generate_suggestions
from app.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class MatchResult:
    match_score: float
    matching_skills: list[str]
    missing_skills: list[str]
    suggestions: list[str]


class MatchingEngine:
    """
    Orchestrates the full resume ↔ job-description matching pipeline.

    Pipeline:
    1. Preprocess both texts (clean → tokenise → lemmatise)
    2. Compute TF-IDF cosine similarity
    3. Identify matching and missing skills
    4. Generate actionable suggestions
    """

    def run(self, resume_text: str, job_text: str) -> MatchResult:
        """
        Execute the matching pipeline.

        Args:
            resume_text: Raw text extracted from the resume.
            job_text: Raw text extracted from the job description.

        Returns:
            MatchResult dataclass with all computed fields.
        """
        logger.info("Starting matching pipeline.")

        # Step 1 – Preprocess
        logger.debug("Preprocessing resume text.")
        processed_resume = preprocess(resume_text)

        logger.debug("Preprocessing job description text.")
        processed_job = preprocess(job_text)

        # Step 2 – Similarity
        match_score = compute_similarity(processed_resume, processed_job)

        # Step 3 – Skill matching (operate on raw text for better recall)
        matching_skills, missing_skills = compute_skill_match(resume_text, job_text)

        # Step 4 – Suggestions
        suggestions = generate_suggestions(match_score, matching_skills, missing_skills)

        logger.info(
            "Matching complete — score: %.2f%%, matching: %d, missing: %d",
            match_score,
            len(matching_skills),
            len(missing_skills),
        )

        return MatchResult(
            match_score=match_score,
            matching_skills=matching_skills,
            missing_skills=missing_skills,
            suggestions=suggestions,
        )
