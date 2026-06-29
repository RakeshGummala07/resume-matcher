"""
Skill matching service: compare resume vs job keywords and generate suggestions.
"""
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Curated skill taxonomy used to anchor keyword matching
SKILL_TAXONOMY: list[str] = [
    # Programming languages
    "python", "java", "javascript", "typescript", "c", "c++", "c#", "go", "rust",
    "ruby", "scala", "kotlin", "swift", "r", "matlab", "perl", "bash", "shell",
    # Web & frameworks
    "django", "flask", "fastapi", "spring", "react", "angular", "vue", "nodejs",
    "express", "nextjs", "nuxtjs", "graphql", "rest", "grpc",
    # Data & ML
    "machine learning", "deep learning", "nlp", "computer vision", "tensorflow",
    "pytorch", "keras", "scikit-learn", "xgboost", "lightgbm", "pandas", "numpy",
    "scipy", "matplotlib", "seaborn", "plotly", "huggingface", "transformers",
    "llm", "gpt", "bert", "generative ai",
    # Data engineering
    "sql", "postgresql", "mysql", "sqlite", "mongodb", "redis", "cassandra",
    "elasticsearch", "spark", "hadoop", "kafka", "airflow", "dbt", "snowflake",
    "bigquery", "redshift", "databricks",
    # Cloud & DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ansible",
    "ci/cd", "github actions", "jenkins", "gitlab", "linux", "nginx",
    # General engineering
    "microservices", "api", "system design", "agile", "scrum", "git",
    "unit testing", "tdd", "devops", "mlops", "data pipeline",
    # Soft / domain
    "communication", "leadership", "problem solving", "project management",
    "statistics", "data analysis", "data visualization", "business intelligence",
]


def _tokenize_for_skill_match(text: str) -> set[str]:
    """Return a lowercase set of words for simple substring membership checks."""
    return set(text.lower().split())


def find_skills(text: str) -> list[str]:
    """
    Identify skills present in a block of text by matching against the taxonomy.

    Args:
        text: Raw or preprocessed text.

    Returns:
        Sorted list of matched skills.
    """
    text_lower = text.lower()
    found: list[str] = [skill for skill in SKILL_TAXONOMY if skill in text_lower]
    logger.debug("Skills found: %s", found)
    return sorted(set(found))


def compute_skill_match(
    resume_text: str, job_text: str
) -> tuple[list[str], list[str]]:
    """
    Compare resume skills against job description skills.

    Args:
        resume_text: Full resume text (raw or preprocessed).
        job_text: Full job description text (raw or preprocessed).

    Returns:
        Tuple of (matching_skills, missing_skills).
    """
    resume_skills = set(find_skills(resume_text))
    job_skills = set(find_skills(job_text))

    matching = sorted(resume_skills & job_skills)
    missing = sorted(job_skills - resume_skills)

    logger.info(
        "Skill match — matching: %d, missing: %d", len(matching), len(missing)
    )
    return matching, missing


def generate_suggestions(
    match_score: float,
    matching_skills: list[str],
    missing_skills: list[str],
) -> list[str]:
    """
    Generate actionable resume improvement suggestions.

    Args:
        match_score: Cosine similarity percentage.
        matching_skills: Skills present in both documents.
        missing_skills: Skills required but absent from resume.

    Returns:
        List of suggestion strings.
    """
    suggestions: list[str] = []

    # Score-based advice
    if match_score < 40:
        suggestions.append(
            "Your resume has a low match with this role. Consider tailoring it "
            "specifically to the job description language and requirements."
        )
    elif match_score < 65:
        suggestions.append(
            "Your resume is a moderate match. Focus on incorporating more keywords "
            "and specific achievements from the job description."
        )
    else:
        suggestions.append(
            "Strong match! Fine-tune your bullet points to mirror the exact "
            "language used in the job posting."
        )

    # Missing skills
    for skill in missing_skills[:8]:
        suggestions.append(
            f"Add '{skill}' to your resume if you have experience with it, "
            "or consider upskilling via a relevant course or project."
        )

    # Matching skills reinforcement
    if matching_skills:
        suggestions.append(
            f"You already demonstrate strong alignment in: "
            f"{', '.join(matching_skills[:6])}. "
            "Quantify these skills with concrete achievements and metrics."
        )

    # Generic best-practices
    if len(matching_skills) < 3:
        suggestions.append(
            "Include a dedicated 'Skills' section listing technical tools, "
            "languages, and frameworks relevant to the position."
        )

    suggestions.append(
        "Use action verbs (e.g., 'designed', 'built', 'optimised', 'led') "
        "and quantify impact wherever possible (e.g., 'reduced latency by 30%')."
    )

    return suggestions
