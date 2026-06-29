"""
Unit tests for the skill matching service.
"""
import pytest

from app.services.skill_matcher import (
    find_skills,
    compute_skill_match,
    generate_suggestions,
)


class TestFindSkills:
    def test_finds_known_skill(self):
        skills = find_skills("We need a Python developer with SQL experience.")
        assert "python" in skills
        assert "sql" in skills

    def test_case_insensitive(self):
        skills = find_skills("PYTHON DEVELOPER")
        assert "python" in skills

    def test_returns_sorted_list(self):
        skills = find_skills("docker kubernetes python")
        assert skills == sorted(skills)

    def test_no_false_positives(self):
        # Use words that have no overlap with the skill taxonomy
        skills = find_skills("The weather today is sunny and warm outside.")
        assert "python" not in skills
        assert "docker" not in skills
        assert "kubernetes" not in skills

    def test_empty_text(self):
        assert find_skills("") == []


class TestComputeSkillMatch:
    def test_matching_and_missing(self):
        resume = "Python developer with experience in sql and docker."
        job = "Looking for Python, sql, kubernetes, and terraform expertise."
        matching, missing = compute_skill_match(resume, job)

        assert "python" in matching
        assert "sql" in matching
        assert "kubernetes" in missing
        assert "terraform" in missing
        assert "docker" not in matching  # not in job

    def test_no_skills_anywhere(self):
        # Use text with no overlap with the skill taxonomy
        matching, missing = compute_skill_match(
            "The weather is sunny today.",
            "Birds fly south in winter."
        )
        assert matching == []
        assert missing == []

    def test_perfect_match(self):
        text = "python sql docker"
        matching, missing = compute_skill_match(text, text)
        assert len(missing) == 0
        assert "python" in matching


class TestGenerateSuggestions:
    def test_returns_list(self):
        result = generate_suggestions(50.0, ["python"], ["kubernetes"])
        assert isinstance(result, list)
        assert len(result) > 0

    def test_low_score_advice(self):
        suggestions = generate_suggestions(20.0, [], ["python", "sql"])
        combined = " ".join(suggestions).lower()
        assert "low" in combined or "tailor" in combined

    def test_high_score_advice(self):
        suggestions = generate_suggestions(85.0, ["python", "sql"], [])
        combined = " ".join(suggestions).lower()
        assert "strong" in combined or "fine" in combined

    def test_missing_skills_appear_in_suggestions(self):
        suggestions = generate_suggestions(60.0, [], ["kubernetes", "terraform"])
        combined = " ".join(suggestions)
        assert "kubernetes" in combined
        assert "terraform" in combined