
"""Downloadable report generation utilities for HireSense AI."""

from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timezone
from typing import Any


def _generated_at() -> str:
    """Return the current UTC timestamp."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _join_items(items: list[Any] | None) -> str:
    """Convert a list into a readable comma-separated string."""
    if not items:
        return "None detected"

    return ", ".join(str(item) for item in items)


def _build_contact_summary(profile: dict[str, Any]) -> dict[str, bool]:
    """Return privacy-safe contact-presence information."""
    contact = profile.get("contact", {})

    return {
        "email_detected": bool(contact.get("has_email")),
        "phone_detected": bool(contact.get("has_phone")),
        "linkedin_detected": bool(contact.get("has_linkedin")),
        "github_detected": bool(contact.get("has_github")),
    }


def build_report_payload(result: dict[str, Any]) -> dict[str, Any]:
    """
    Build a clean report payload.

    Raw resume text, phone numbers and email addresses are intentionally
    excluded from downloaded reports.
    """
    analysis_type = result.get("analysis_type", "unknown")
    profile = result.get("resume_profile", {})

    payload: dict[str, Any] = {
        "report_name": "HireSense AI Analysis Report",
        "generated_at_utc": _generated_at(),
        "analysis_type": analysis_type,
        "contact_presence": _build_contact_summary(profile),
        "detected_sections": profile.get("sections", {}),
        "detected_skills": profile.get("skills", []),
        "skills_by_category": profile.get("skills_by_category", {}),
        "action_verbs": profile.get("action_verbs", []),
        "measurable_achievements": profile.get("achievements", []),
        "resume_statistics": profile.get("statistics", {}),
    }

    if analysis_type == "resume_job_match":
        standalone_review = result.get("standalone_review", {})

        payload.update(
            {
                "overall_match_score": result.get("overall_score", 0),
                "match_level": result.get("match_level", ""),
                "semantic_similarity_score": result.get(
                    "semantic_score",
                    0,
                ),
                "required_skill_coverage_score": result.get(
                    "skill_coverage_score",
                    0,
                ),
                "resume_structure_score": result.get(
                    "section_score",
                    0,
                ),
                "content_quality_score": result.get(
                    "content_quality_score",
                    0,
                ),
                "scoring_weights": result.get("scoring_weights", {}),
                "matched_skills": result.get("matched_skills", []),
                "missing_skills": result.get("missing_skills", []),
                "additional_resume_skills": result.get(
                    "additional_resume_skills",
                    [],
                ),
                "job_category_matches": result.get(
                    "category_matches",
                    {},
                ),
                "detected_job_skills": result.get(
                    "detected_job_skills",
                    [],
                ),
                "standalone_cv_score": standalone_review.get(
                    "total_score",
                    0,
                ),
                "standalone_cv_level": standalone_review.get(
                    "profile_level",
                    "",
                ),
                "standalone_category_scores": standalone_review.get(
                    "category_scores",
                    {},
                ),
                "strengths": standalone_review.get("strengths", []),
                "recommendations": result.get("recommendations", []),
            }
        )

    elif analysis_type == "standalone_cv_review":
        career_alignment = []

        for career in result.get("career_alignment", [])[:10]:
            career_alignment.append(
                {
                    "career": career.get("career", ""),
                    "alignment_score": career.get(
                        "alignment_score",
                        0,
                    ),
                    "matched_skills": career.get(
                        "matched_skills",
                        [],
                    ),
                }
            )

        payload.update(
            {
                "overall_cv_score": result.get("overall_score", 0),
                "profile_level": result.get("profile_level", ""),
                "primary_direction": result.get(
                    "primary_direction",
                    "",
                ),
                "category_scores": result.get("category_scores", {}),
                "category_max_scores": result.get(
                    "category_max_scores",
                    {},
                ),
                "category_notes": result.get("category_notes", {}),
                "strengths": result.get("strengths", []),
                "recommendations": result.get("recommendations", []),
                "career_alignment": career_alignment,
            }
        )

    return payload


def generate_json_report(result: dict[str, Any]) -> str:
    """Generate a formatted JSON report."""
    payload = build_report_payload(result)

    return json.dumps(
        payload,
        ensure_ascii=False,
        indent=2,
        default=str,
    )


def generate_text_report(result: dict[str, Any]) -> str:
    """Generate a readable plain-text report."""
    payload = build_report_payload(result)
    lines: list[str] = []

    lines.append("=" * 68)
    lines.append("HIRESENSE AI ANALYSIS REPORT")
    lines.append("=" * 68)
    lines.append(
        f"Generated at: {payload.get('generated_at_utc', '')}"
    )
    lines.append(
        f"Analysis type: {payload.get('analysis_type', '')}"
    )
    lines.append("")

    analysis_type = payload.get("analysis_type")

    if analysis_type == "resume_job_match":
        lines.extend(
            [
                "RESUME-JOB COMPATIBILITY",
                "-" * 68,
                (
                    "Overall Match Score: "
                    f"{payload.get('overall_match_score', 0)}/100"
                ),
                f"Match Level: {payload.get('match_level', '')}",
                (
                    "Semantic Similarity: "
                    f"{payload.get('semantic_similarity_score', 0)}/100"
                ),
                (
                    "Required Skill Coverage: "
                    f"{payload.get('required_skill_coverage_score', 0)}/100"
                ),
                (
                    "Resume Structure: "
                    f"{payload.get('resume_structure_score', 0)}/100"
                ),
                (
                    "Content Quality: "
                    f"{payload.get('content_quality_score', 0)}/100"
                ),
                "",
                "MATCHED SKILLS",
                _join_items(payload.get("matched_skills")),
                "",
                "MISSING OR UNCLEAR JOB SKILLS",
                _join_items(payload.get("missing_skills")),
                "",
                "ADDITIONAL RESUME SKILLS",
                _join_items(
                    payload.get("additional_resume_skills")
                ),
                "",
            ]
        )

        category_matches = payload.get(
            "job_category_matches",
            {},
        )

        lines.append("CATEGORY MATCHES")

        if category_matches:
            for category, score in category_matches.items():
                lines.append(f"- {category}: {score}%")
        else:
            lines.append("- No structured categories detected.")

        lines.append("")

    elif analysis_type == "standalone_cv_review":
        lines.extend(
            [
                "COMPUTER ENGINEERING CV REVIEW",
                "-" * 68,
                (
                    "Overall CV Score: "
                    f"{payload.get('overall_cv_score', 0)}/100"
                ),
                f"Profile Level: {payload.get('profile_level', '')}",
                (
                    "Primary Career Direction: "
                    f"{payload.get('primary_direction', '')}"
                ),
                "",
                "CATEGORY SCORES",
            ]
        )

        category_scores = payload.get("category_scores", {})
        maximum_scores = payload.get(
            "category_max_scores",
            {},
        )

        for category, score in category_scores.items():
            maximum = maximum_scores.get(category, 0)
            lines.append(f"- {category}: {score}/{maximum}")

        lines.append("")
        lines.append("CAREER ALIGNMENT")

        for career in payload.get("career_alignment", [])[:5]:
            lines.append(
                f"- {career.get('career')}: "
                f"{career.get('alignment_score')}%"
            )

        lines.append("")

    lines.append("DETECTED RESUME SECTIONS")
    sections = payload.get("detected_sections", {})

    for section, detected in sections.items():
        status = "Detected" if detected else "Not detected"
        lines.append(f"- {section}: {status}")

    lines.append("")
    lines.append("DETECTED SKILLS")
    lines.append(_join_items(payload.get("detected_skills")))
    lines.append("")

    achievements = payload.get(
        "measurable_achievements",
        [],
    )

    lines.append("MEASURABLE ACHIEVEMENTS")

    if achievements:
        for achievement in achievements:
            lines.append(f"- {achievement}")
    else:
        lines.append("- None detected.")

    lines.append("")
    lines.append("STRENGTHS")

    strengths = payload.get("strengths", [])

    if strengths:
        for strength in strengths:
            lines.append(f"- {strength}")
    else:
        lines.append("- No major strengths were automatically identified.")

    lines.append("")
    lines.append("PRIORITY RECOMMENDATIONS")

    recommendations = payload.get("recommendations", [])

    if recommendations:
        for index, recommendation in enumerate(
            recommendations,
            start=1,
        ):
            lines.append(f"{index}. {recommendation}")
    else:
        lines.append("No recommendations were generated.")

    lines.append("")
    lines.append("=" * 68)
    lines.append(
        "This automated result is intended for resume improvement and "
        "does not represent a hiring decision."
    )
    lines.append("=" * 68)

    return "\n".join(lines)


def generate_csv_report(result: dict[str, Any]) -> str:
    """Generate a structured CSV report."""
    payload = build_report_payload(result)
    output = io.StringIO()

    writer = csv.DictWriter(
        output,
        fieldnames=["section", "metric", "value"],
    )

    writer.writeheader()

    def add_row(
        section: str,
        metric: str,
        value: Any,
    ) -> None:
        if isinstance(value, list):
            formatted_value = _join_items(value)
        elif isinstance(value, dict):
            formatted_value = json.dumps(
                value,
                ensure_ascii=False,
            )
        else:
            formatted_value = value

        writer.writerow(
            {
                "section": section,
                "metric": metric,
                "value": formatted_value,
            }
        )

    add_row(
        "Report",
        "Analysis Type",
        payload.get("analysis_type"),
    )
    add_row(
        "Report",
        "Generated At",
        payload.get("generated_at_utc"),
    )

    if payload.get("analysis_type") == "resume_job_match":
        add_row(
            "Scores",
            "Overall Match Score",
            payload.get("overall_match_score"),
        )
        add_row(
            "Scores",
            "Match Level",
            payload.get("match_level"),
        )
        add_row(
            "Scores",
            "Semantic Similarity",
            payload.get("semantic_similarity_score"),
        )
        add_row(
            "Scores",
            "Required Skill Coverage",
            payload.get("required_skill_coverage_score"),
        )
        add_row(
            "Scores",
            "Resume Structure",
            payload.get("resume_structure_score"),
        )
        add_row(
            "Scores",
            "Content Quality",
            payload.get("content_quality_score"),
        )
        add_row(
            "Skills",
            "Matched Skills",
            payload.get("matched_skills"),
        )
        add_row(
            "Skills",
            "Missing Skills",
            payload.get("missing_skills"),
        )
        add_row(
            "Skills",
            "Additional Resume Skills",
            payload.get("additional_resume_skills"),
        )

        for category, score in payload.get(
            "job_category_matches",
            {},
        ).items():
            add_row(
                "Job Category Match",
                category,
                score,
            )

    elif payload.get("analysis_type") == "standalone_cv_review":
        add_row(
            "Scores",
            "Overall CV Score",
            payload.get("overall_cv_score"),
        )
        add_row(
            "Scores",
            "Profile Level",
            payload.get("profile_level"),
        )
        add_row(
            "Career",
            "Primary Direction",
            payload.get("primary_direction"),
        )

        category_scores = payload.get("category_scores", {})
        maximum_scores = payload.get(
            "category_max_scores",
            {},
        )

        for category, score in category_scores.items():
            maximum = maximum_scores.get(category, 0)

            add_row(
                "CV Category Score",
                category,
                f"{score}/{maximum}",
            )

        for career in payload.get("career_alignment", []):
            add_row(
                "Career Alignment",
                career.get("career", ""),
                career.get("alignment_score", 0),
            )

    for section, detected in payload.get(
        "detected_sections",
        {},
    ).items():
        add_row(
            "Resume Sections",
            section,
            detected,
        )

    add_row(
        "Resume",
        "Detected Skills",
        payload.get("detected_skills"),
    )
    add_row(
        "Resume",
        "Action Verbs",
        payload.get("action_verbs"),
    )
    add_row(
        "Resume",
        "Measurable Achievements",
        payload.get("measurable_achievements"),
    )

    for index, strength in enumerate(
        payload.get("strengths", []),
        start=1,
    ):
        add_row(
            "Strengths",
            f"Strength {index}",
            strength,
        )

    for index, recommendation in enumerate(
        payload.get("recommendations", []),
        start=1,
    ):
        add_row(
            "Recommendations",
            f"Recommendation {index}",
            recommendation,
        )

    return output.getvalue()