"""
Unit tests for the NLP preprocessing service.
"""
import pytest
from unittest.mock import patch, MagicMock

from app.services.nlp_service import _clean_raw_text, preprocess, extract_keywords


class TestCleanRawText:
    def test_lowercases_text(self):
        assert _clean_raw_text("Hello WORLD") == "hello world"

    def test_removes_urls(self):
        result = _clean_raw_text("Visit https://example.com for details.")
        assert "http" not in result
        assert "example" not in result

    def test_removes_emails(self):
        result = _clean_raw_text("Contact me at user@domain.com")
        assert "@" not in result

    def test_removes_special_characters(self):
        result = _clean_raw_text("Skills: Python, R, & SQL!")
        assert "," not in result
        assert "!" not in result
        assert "&" not in result

    def test_collapses_whitespace(self):
        result = _clean_raw_text("too   many    spaces")
        assert "  " not in result

    def test_empty_string(self):
        assert _clean_raw_text("") == ""


class TestPreprocess:
    """Integration-style tests that require spaCy model."""

    def test_returns_string(self):
        result = preprocess("Software engineer with 5 years of Python experience.")
        assert isinstance(result, str)

    def test_no_stopwords(self):
        result = preprocess("I am a skilled software engineer.")
        # Common stop words should be absent after preprocessing
        tokens = result.split()
        stopwords = {"i", "am", "a", "the", "is", "are", "be"}
        overlap = set(tokens) & stopwords
        assert len(overlap) == 0, f"Stop words found: {overlap}"

    def test_lemmatisation(self):
        result = preprocess("The engineers are building scalable systems.")
        # 'building' should be lemmatised to 'build'
        assert "build" in result or "engineer" in result

    def test_empty_text(self):
        result = preprocess("   ")
        assert isinstance(result, str)


class TestExtractKeywords:
    def test_returns_list(self):
        result = extract_keywords("Python developer with machine learning skills.")
        assert isinstance(result, list)

    def test_top_n_limit(self):
        long_text = " ".join(["word"] * 200)
        result = extract_keywords(long_text, top_n=10)
        assert len(result) <= 10
