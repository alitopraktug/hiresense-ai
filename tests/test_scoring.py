import pytest

from analyzer import (
    analyze_resume_for_job,
    analyze_standalone_resume,
    calculate_lexical_similarity,
    calculate_skill_match,
)
from scoring import CATEGORY_MAX_SCORES


def test_rubric_sums_to_100():
    assert sum(CATEGORY_MAX_SCORES.values()) == 100


def test_standalone_scores_within_bounds(resume_text):
    result = analyze_standalone_resume(resume_text)
    assert 0 <= result["overall_score"] <= 100
    for category, score in result["category_scores"].items():
        assert 0 <= score <= result["category_max_scores"][category]


def test_strong_resume_beats_weak_resume(resume_text):
    weak = "John Smith\nI like computers and want a job."
    assert (
        analyze_standalone_resume(resume_text)["overall_score"]
        > analyze_standalone_resume(weak)["overall_score"]
    )


def test_job_match_without_model_uses_tfidf(resume_text, job_text):
    result = analyze_resume_for_job(None, resume_text, job_text)
    assert result["similarity_method"] == "tf-idf"
    assert 0 <= result["overall_score"] <= 100
    assert "React" in result["matched_skills"]
    assert "Kubernetes" in result["missing_skills"]


def test_relevant_job_scores_higher_than_unrelated(resume_text, job_text):
    unrelated = "Head chef wanted. Experience with French cuisine, pastry and kitchen management."
    related = analyze_resume_for_job(None, resume_text, job_text)["overall_score"]
    other = analyze_resume_for_job(None, resume_text, unrelated)["overall_score"]
    assert related > other


def test_lexical_similarity_bounds():
    assert calculate_lexical_similarity("python react", "python react") == pytest.approx(100.0)
    assert calculate_lexical_similarity("python", "cooking") == 0.0
    assert calculate_lexical_similarity("", "") == 0.0


def test_skill_match_coverage():
    match = calculate_skill_match(["Python", "Git"], ["Python", "Docker"])
    assert match["matched_skills"] == ["Python"]
    assert match["missing_skills"] == ["Docker"]
    assert match["skill_coverage_score"] == 50.0


@pytest.mark.parametrize("bad", ["", "   "])
def test_empty_input_rejected(bad):
    with pytest.raises(ValueError):
        analyze_standalone_resume(bad)
