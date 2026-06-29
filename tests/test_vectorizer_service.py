"""
Unit tests for the TF-IDF vectoriser service.
"""
import pytest

from app.services.vectorizer_service import compute_similarity, get_tfidf_top_terms


class TestComputeSimilarity:
    def test_identical_texts_return_100(self):
        text = "python machine learning data science"
        score = compute_similarity(text, text)
        assert score == pytest.approx(100.0, abs=0.1)

    def test_completely_different_texts_return_low_score(self):
        score = compute_similarity("python sql docker", "cooking recipes baking bread")
        assert score < 20.0

    def test_partial_overlap_returns_midrange(self):
        resume = "python sql machine learning data analysis"
        job = "python javascript react machine learning"
        score = compute_similarity(resume, job)
        assert 20.0 < score < 90.0

    def test_returns_float(self):
        score = compute_similarity("hello world", "world peace")
        assert isinstance(score, float)

    def test_score_between_0_and_100(self):
        score = compute_similarity("abc def", "xyz uvw")
        assert 0.0 <= score <= 100.0

    def test_empty_strings_return_zero(self):
        score = compute_similarity("", "")
        assert score == 0.0


class TestGetTfidfTopTerms:
    def test_returns_list(self):
        result = get_tfidf_top_terms("python developer machine learning sql")
        assert isinstance(result, list)

    def test_respects_top_n(self):
        text = "python java sql docker kubernetes terraform ansible aws azure gcp"
        result = get_tfidf_top_terms(text, top_n=5)
        assert len(result) <= 5

    def test_empty_text(self):
        result = get_tfidf_top_terms("")
        assert result == []
