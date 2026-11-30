"""Semantic analysis and skill-gap engine for HireSense AI."""

from __future__ import annotations

import math
import re
from collections import Counter
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # heavy ML dependencies are imported lazily
    import numpy as np
    from sentence_transformers import SentenceTransformer

from resume_parser import (
    build_resume_profile,
    extract_skills,
    flatten_skills,
)
from scoring import score_computer_engineering_resume
from skill_database import CAREER_PATHS


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_embedding_model() -> SentenceTransformer:
    """
    Load the Sentence-BERT embedding model.

    Streamlit caching will be added in app.py so the model is not loaded
    again after every interface interaction.
    """
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


def _chunk_text(text: str, max_words: int = 180) -> list[str]:
    """
    Split long documents into smaller chunks.

    Chunking reduces the amount of important resume or job-description
    content lost through transformer input truncation.
    """
    cleaned_text = " ".join(text.split())

    if not cleaned_text:
        return []

    words = cleaned_text.split()

    return [
        " ".join(words[index:index + max_words])
        for index in range(0, len(words), max_words)
    ]


def create_document_embedding(
    model: SentenceTransformer,
    text: str,
) -> np.ndarray:
    """
    Generate one normalized embedding for a complete document.

    Each text chunk is encoded separately. Chunk embeddings are averaged
    and normalized into a single document representation.
    """
    import numpy as np

    chunks = _chunk_text(text)

    if not chunks:
        raise ValueError("The document does not contain enough text to analyze.")

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    document_embedding = np.mean(embeddings, axis=0)

    norm = np.linalg.norm(document_embedding)

    if norm > 0:
        document_embedding = document_embedding / norm

    return document_embedding


def calculate_semantic_similarity(
    model: SentenceTransformer,
    resume_text: str,
    job_text: str,
) -> float:
    """Calculate semantic resume-job similarity as a 0-100 score."""
    import numpy as np
    from sklearn.metrics.pairwise import cosine_similarity

    resume_embedding = create_document_embedding(model, resume_text)
    job_embedding = create_document_embedding(model, job_text)

    raw_similarity = cosine_similarity(
        resume_embedding.reshape(1, -1),
        job_embedding.reshape(1, -1),
    )[0][0]

    similarity_score = float(np.clip(raw_similarity, 0.0, 1.0) * 100)

    return round(similarity_score, 2)


_STOPWORDS = frozenset(
    "a an and are as at be by for from has have in is it of on or our "
    "that the this to we will with you your".split()
)


def calculate_lexical_similarity(resume_text: str, job_text: str) -> float:
    """
    Dependency-free TF-IDF cosine similarity as a 0-100 score.

    Used when no embedding model is available (for example inside the
    lightweight agent skill). Less accurate than Sentence-BERT, but fast
    and fully deterministic.
    """
    def tokens(text: str) -> list[str]:
        return [
            t for t in re.findall(r"[a-z0-9+#.]+", text.lower())
            if len(t) > 1 and t not in _STOPWORDS
        ]

    docs = [Counter(tokens(resume_text)), Counter(tokens(job_text))]
    vocab = set(docs[0]) | set(docs[1])
    if not vocab:
        return 0.0

    idf = {
        term: math.log(3 / (1 + sum(term in d for d in docs))) + 1
        for term in vocab
    }
    vectors = [{t: c * idf[t] for t, c in d.items()} for d in docs]
    dot = sum(v * vectors[1].get(t, 0.0) for t, v in vectors[0].items())
    norms = [math.sqrt(sum(v * v for v in vec.values())) for vec in vectors]
    if not all(norms):
        return 0.0
    return round(dot / (norms[0] * norms[1]) * 100, 2)


def calculate_skill_match(
    resume_skills: list[str],
    job_skills: list[str],
) -> dict[str, Any]:
    """Compare detected resume and job skills."""
    resume_set = set(resume_skills)
    job_set = set(job_skills)

    matched = sorted(resume_set.intersection(job_set))
    missing = sorted(job_set.difference(resume_set))
    additional = sorted(resume_set.difference(job_set))

    if job_set:
        coverage = len(matched) / len(job_set) * 100
    else:
        coverage = 0.0

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "additional_resume_skills": additional,
        "skill_coverage_score": round(coverage, 2),
        "detected_job_skill_count": len(job_set),
        "detected_resume_skill_count": len(resume_set),
    }


def calculate_category_matches(
    resume_skills_by_category: dict[str, list[str]],
    job_skills_by_category: dict[str, list[str]],
) -> dict[str, float]:
    """Calculate skill coverage for each category required by the job."""
    category_scores: dict[str, float] = {}

    for category, required_skills in job_skills_by_category.items():
        if not required_skills:
            continue

        resume_skills = set(resume_skills_by_category.get(category, []))
        required_set = set(required_skills)

        matched_count = len(resume_skills.intersection(required_set))
        score = matched_count / len(required_set) * 100

        category_scores[category] = round(score, 2)

    return category_scores


def calculate_resume_section_score(profile: dict[str, Any]) -> float:
    """Calculate job-matching section quality as a 0-100 score."""
    required_sections = [
        "Education",
        "Experience",
        "Projects",
        "Technical Skills",
    ]

    detected_count = sum(
        profile["sections"].get(section, False)
        for section in required_sections
    )

    return round(detected_count / len(required_sections) * 100, 2)


def calculate_content_quality_score(
    standalone_review: dict[str, Any],
) -> float:
    """Create a 0-100 content quality score from relevant rubric categories."""
    category_scores = standalone_review["category_scores"]
    maximum_scores = standalone_review["category_max_scores"]

    selected_categories = [
        "Projects",
        "Experience & Internships",
        "Measurable Achievements",
        "Professional Identity",
    ]

    earned = sum(category_scores[category] for category in selected_categories)
    maximum = sum(maximum_scores[category] for category in selected_categories)

    return round(earned / maximum * 100, 2) if maximum else 0.0


def get_match_level(score: float) -> str:
    """Convert overall job-match score into a readable label."""
    if score >= 85:
        return "Excellent Match"
    if score >= 70:
        return "Strong Match"
    if score >= 55:
        return "Moderate Match"
    if score >= 40:
        return "Low Match"
    return "Weak Match"


def calculate_career_alignment(
    resume_skills: list[str],
) -> list[dict[str, Any]]:
    """
    Estimate career alignment based only on skills demonstrated in the CV.

    The score is not a hiring decision. It shows how closely the detected
    resume skills align with each technical career profile.
    """
    resume_set = set(resume_skills)
    results: list[dict[str, Any]] = []

    for career, expected_skills in CAREER_PATHS.items():
        expected_set = set(expected_skills)
        matched_skills = sorted(resume_set.intersection(expected_set))

        score = (
            len(matched_skills) / len(expected_set) * 100
            if expected_set
            else 0.0
        )

        results.append(
            {
                "career": career,
                "alignment_score": round(score, 2),
                "matched_skills": matched_skills,
                "missing_profile_skills": sorted(
                    expected_set.difference(resume_set)
                ),
            }
        )

    return sorted(
        results,
        key=lambda item: item["alignment_score"],
        reverse=True,
    )


def generate_job_match_recommendations(
    profile: dict[str, Any],
    skill_match: dict[str, Any],
    category_scores: dict[str, float],
    semantic_score: float,
) -> list[str]:
    """Generate ethical, evidence-based job matching recommendations."""
    recommendations: list[str] = []

    missing_skills = skill_match["missing_skills"]

    if missing_skills:
        visible_skills = ", ".join(missing_skills[:6])
        recommendations.append(
            "The job description emphasizes the following skills that are not "
            f"clearly demonstrated in the resume: {visible_skills}. "
            "Mention them only if you have genuine experience using them."
        )

    weak_categories = [
        category
        for category, score in category_scores.items()
        if score < 50
    ]

    if weak_categories:
        recommendations.append(
            "Provide stronger evidence for these job-related categories: "
            + ", ".join(weak_categories[:4])
            + "."
        )

    if semantic_score < 60:
        recommendations.append(
            "Rewrite the professional summary and strongest project bullets "
            "using terminology that truthfully reflects the target role."
        )

    if not profile["sections"].get("Professional Summary", False):
        recommendations.append(
            "Add a two-to-three-line professional summary tailored to the role."
        )

    if not profile["achievements"]:
        recommendations.append(
            "Add measurable outcomes such as model accuracy, dataset size, "
            "performance improvement, project scale, or delivery time."
        )

    if not profile["contact"].get("has_github"):
        recommendations.append(
            "Add a GitHub link so technical projects can be verified."
        )

    if profile["statistics"]["word_count"] < 250:
        recommendations.append(
            "The resume appears short. Add stronger evidence rather than "
            "filling it with unrelated keywords."
        )

    if not recommendations:
        recommendations.append(
            "The resume already shows strong alignment. Focus on keeping "
            "project outcomes concise and role-specific."
        )

    return list(dict.fromkeys(recommendations))[:8]


def analyze_resume_for_job(
    model: SentenceTransformer | None,
    resume_text: str,
    job_text: str,
) -> dict[str, Any]:
    """
    Run the complete resume-job compatibility analysis.
    """
    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    if not job_text.strip():
        raise ValueError("Job description cannot be empty.")

    resume_profile = build_resume_profile(resume_text)
    standalone_review = score_computer_engineering_resume(resume_profile)

    job_skills_by_category = extract_skills(job_text)
    job_skills = flatten_skills(job_skills_by_category)

    if model is not None:
        semantic_score = calculate_semantic_similarity(
            model,
            resume_text,
            job_text,
        )
        similarity_method = "sentence-bert"
    else:
        semantic_score = calculate_lexical_similarity(resume_text, job_text)
        similarity_method = "tf-idf"

    skill_match = calculate_skill_match(
        resume_profile["skills"],
        job_skills,
    )

    category_matches = calculate_category_matches(
        resume_profile["skills_by_category"],
        job_skills_by_category,
    )

    section_score = calculate_resume_section_score(resume_profile)
    content_quality_score = calculate_content_quality_score(
        standalone_review
    )

    if job_skills:
        overall_score = (
            semantic_score * 0.45
            + skill_match["skill_coverage_score"] * 0.35
            + section_score * 0.10
            + content_quality_score * 0.10
        )

        scoring_weights = {
            "Semantic Similarity": 45,
            "Required Skill Coverage": 35,
            "Resume Structure": 10,
            "Content Quality": 10,
        }
    else:
        # When no structured skills are detected, rely more heavily on
        # semantic compatibility rather than producing a false skill penalty.
        overall_score = (
            semantic_score * 0.70
            + section_score * 0.15
            + content_quality_score * 0.15
        )

        scoring_weights = {
            "Semantic Similarity": 70,
            "Resume Structure": 15,
            "Content Quality": 15,
        }

    overall_score = round(min(max(float(overall_score), 0.0), 100.0), 2)

    recommendations = generate_job_match_recommendations(
        resume_profile,
        skill_match,
        category_matches,
        semantic_score,
    )

    return {
        "analysis_type": "resume_job_match",
        "overall_score": overall_score,
        "match_level": get_match_level(overall_score),
        "semantic_score": semantic_score,
        "similarity_method": similarity_method,
        "skill_coverage_score": skill_match["skill_coverage_score"],
        "section_score": section_score,
        "content_quality_score": content_quality_score,
        "scoring_weights": scoring_weights,
        "matched_skills": skill_match["matched_skills"],
        "missing_skills": skill_match["missing_skills"],
        "additional_resume_skills": skill_match[
            "additional_resume_skills"
        ],
        "category_matches": category_matches,
        "detected_job_skills": job_skills,
        "resume_profile": resume_profile,
        "standalone_review": standalone_review,
        "recommendations": recommendations,
    }


def analyze_standalone_resume(
    resume_text: str,
) -> dict[str, Any]:
    """
    Analyze a Computer Engineering resume without a job description.
    """
    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    profile = build_resume_profile(resume_text)
    review = score_computer_engineering_resume(profile)
    career_alignment = calculate_career_alignment(profile["skills"])

    primary_direction = (
        career_alignment[0]["career"]
        if career_alignment
        else "Not enough technical evidence"
    )

    return {
        "analysis_type": "standalone_cv_review",
        "overall_score": review["total_score"],
        "profile_level": review["profile_level"],
        "primary_direction": primary_direction,
        "category_scores": review["category_scores"],
        "category_max_scores": review["category_max_scores"],
        "category_notes": review["category_notes"],
        "strengths": review["strengths"],
        "recommendations": review["recommendations"],
        "career_alignment": career_alignment,
        "resume_profile": profile,
    }