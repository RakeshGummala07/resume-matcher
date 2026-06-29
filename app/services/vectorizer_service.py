"""
Vectorisation service: TF-IDF + cosine similarity.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


def compute_similarity(resume_text: str, job_text: str) -> float:
    """
    Compute TF-IDF cosine similarity between two preprocessed texts.

    Args:
        resume_text: Preprocessed resume string.
        job_text: Preprocessed job description string.

    Returns:
        Cosine similarity as a percentage (0.0 – 100.0).
    """
    vectorizer = TfidfVectorizer(
        max_features=settings.TFIDF_MAX_FEATURES,
        ngram_range=settings.TFIDF_NGRAM_RANGE,
        sublinear_tf=True,
    )

    try:
        tfidf_matrix = vectorizer.fit_transform([resume_text, job_text])
    except ValueError as exc:
        logger.error("TF-IDF vectorisation failed: %s", exc)
        return 0.0

    similarity: float = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
    score = round(float(similarity) * 100, 2)
    logger.info("Cosine similarity score: %.2f%%", score)
    return score


def get_tfidf_top_terms(text: str, top_n: int = 30) -> list[str]:
    """
    Extract the highest TF-IDF-weighted unigrams from a single document.

    Args:
        text: Preprocessed text.
        top_n: Number of top terms to return.

    Returns:
        List of term strings sorted by descending TF-IDF weight.
    """
    vectorizer = TfidfVectorizer(
        max_features=settings.TFIDF_MAX_FEATURES,
        ngram_range=(1, 1),
        sublinear_tf=True,
    )
    try:
        matrix = vectorizer.fit_transform([text])
    except ValueError:
        return []

    feature_names: list[str] = vectorizer.get_feature_names_out().tolist()
    scores: np.ndarray = matrix.toarray()[0]
    top_indices = scores.argsort()[::-1][:top_n]
    return [feature_names[i] for i in top_indices if scores[i] > 0]
