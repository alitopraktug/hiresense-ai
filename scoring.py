"""Explainable scoring engine for Computer Engineering resumes."""

from __future__ import annotations

import re
from typing import Any


CATEGORY_MAX_SCORES = {
    "Technical Skills": 20,
    "Projects": 20,
    "Experience & Internships": 15,
    "Education": 10,
    "GitHub & Portfolio": 10,
    "Measurable Achievements": 10,
    "ATS Structure & Readability": 10,
    "Professional Identity": 5,
}


def _contains_any(text: str, keywords: list[str]) -> bool:
    """Return True when at least one keyword exists in text."""
    lowered = text.lower()
    return any(keyword.lower() in lowered for keyword in keywords)


def _score_technical_skills(profile: dict[str, Any]) -> tuple[int, list[str]]:
    """Score technical breadth, diversity, and evidence."""
    skills_by_category = profile["skills_by_category"]

    technical_categories = {
        category: skills
        for category, skills in skills_by_category.items()
        if category != "Soft Skills" and skills
    }

    technical_skills = {
        skill
        for skills in technical_categories.values()
        for skill in skills
    }

    skill_count = len(technical_skills)
    category_count = len(technical_categories)
    action_count = len(profile["action_verbs"])
    achievement_count = len(profile["achievements"])

    score = 0
    notes: list[str] = []

    if skill_count >= 18:
        score += 12
    elif skill_count >= 12:
        score += 10
    elif skill_count >= 8:
        score += 8
    elif skill_count >= 5:
        score += 6
    elif skill_count >= 3:
        score += 4
    elif skill_count > 0:
        score += 2

    if category_count >= 6:
        score += 4
    elif category_count >= 4:
        score += 3
    elif category_count >= 2:
        score += 2
    elif category_count == 1:
        score += 1

    if action_count >= 8 and achievement_count >= 2:
        score += 4
        notes.append("Technical skills are supported by strong action-oriented evidence.")
    elif action_count >= 5:
        score += 3
        notes.append("Several technical activities are described with action verbs.")
    elif action_count >= 2:
        score += 2
    elif skill_count > 0:
        score += 1

    if skill_count >= 8:
        notes.append(f"{skill_count} technical skills were detected.")
    else:
        notes.append("The technical skills section could show more relevant tools.")

    if category_count >= 4:
        notes.append("The resume demonstrates technical breadth across multiple areas.")

    return min(score, 20), notes


def _score_projects(profile: dict[str, Any]) -> tuple[int, list[str]]:
    """Score project presence, depth, evidence, and links."""
    text = profile["text"].lower()
    sections = profile["sections"]
    contact = profile["contact"]
    achievements = profile["achievements"]
    actions = profile["action_verbs"]
    skills = profile["skills"]

    score = 0
    notes: list[str] = []

    if sections.get("Projects", False):
        score += 5
        notes.append("A dedicated projects section was detected.")

    project_terms = re.findall(
        r"\b(project|projects|developed|implemented|built|designed|created|trained)\b",
        text,
    )

    if len(project_terms) >= 10:
        score += 5
    elif len(project_terms) >= 6:
        score += 4
    elif len(project_terms) >= 3:
        score += 3
    elif project_terms:
        score += 1

    if len(skills) >= 12:
        score += 4
    elif len(skills) >= 7:
        score += 3
    elif len(skills) >= 3:
        score += 2

    if len(achievements) >= 3:
        score += 3
        notes.append("Project descriptions include measurable outcomes.")
    elif achievements:
        score += 2
    else:
        notes.append("Project descriptions should include measurable outcomes.")

    if contact.get("has_github"):
        score += 2

    if _contains_any(
        text,
        [
            "repository",
            "github.com",
            "live demo",
            "deployed",
            "deployment",
            "vercel.app",
            "streamlit.app",
        ],
    ):
        score += 1
        notes.append("Project evidence or deployment information was detected.")

    if not sections.get("Projects", False):
        notes.append("Add a clearly titled Projects section.")

    return min(score, 20), notes


def _score_experience(profile: dict[str, Any]) -> tuple[int, list[str]]:
    """Score work and internship experience."""
    text = profile["text"].lower()
    sections = profile["sections"]
    actions = profile["action_verbs"]
    achievements = profile["achievements"]

    score = 0
    notes: list[str] = []

    has_experience_section = sections.get("Experience", False)
    has_experience_terms = _contains_any(
        text,
        [
            "intern",
            "internship",
            "work experience",
            "professional experience",
            "software engineer",
            "developer",
            "research assistant",
            "freelance",
        ],
    )

    if has_experience_section:
        score += 5
        notes.append("A dedicated experience section was detected.")

    if has_experience_terms:
        score += 4
        notes.append("Relevant work or internship experience was detected.")

    if len(actions) >= 8:
        score += 3
    elif len(actions) >= 4:
        score += 2
    elif actions:
        score += 1

    if len(achievements) >= 3:
        score += 3
    elif achievements:
        score += 2

    if not has_experience_section and not has_experience_terms:
        notes.append(
            "No clear internship or professional experience was detected. "
            "Strong academic and personal projects can help compensate for this."
        )

    return min(score, 15), notes


def _score_education(profile: dict[str, Any]) -> tuple[int, list[str]]:
    """Score education information."""
    text = profile["text"].lower()
    sections = profile["sections"]

    score = 0
    notes: list[str] = []

    if sections.get("Education", False):
        score += 4
        notes.append("A dedicated education section was detected.")

    if _contains_any(
        text,
        [
            "computer engineering",
            "computer science",
            "software engineering",
            "bilgisayar mühendisliği",
        ],
    ):
        score += 2
        notes.append("A relevant computing degree was detected.")

    if _contains_any(
        text,
        [
            "university",
            "üniversitesi",
            "bachelor",
            "b.sc",
            "bsc",
            "undergraduate",
        ],
    ):
        score += 2

    if re.search(r"\b(20\d{2}|expected graduation|graduation date)\b", text):
        score += 1

    if _contains_any(
        text,
        [
            "relevant coursework",
            "courses",
            "data structures",
            "algorithms",
            "operating systems",
            "database systems",
            "computer networks",
        ],
    ):
        score += 1
        notes.append("Relevant coursework or engineering fundamentals were detected.")

    if not sections.get("Education", False):
        notes.append("Add a clearly labeled Education section.")

    return min(score, 10), notes


def _score_portfolio(profile: dict[str, Any]) -> tuple[int, list[str]]:
    """Score professional links and project evidence."""
    text = profile["text"].lower()
    contact = profile["contact"]

    score = 0
    notes: list[str] = []

    if contact.get("has_github"):
        score += 4
        notes.append("GitHub profile detected.")
    else:
        notes.append("Add a GitHub profile link.")

    if contact.get("has_linkedin"):
        score += 2
        notes.append("LinkedIn profile detected.")
    else:
        notes.append("Add a LinkedIn profile link.")

    if _contains_any(
        text,
        [
            "portfolio",
            "personal website",
            "website:",
            "my website",
        ],
    ):
        score += 2

    if _contains_any(
        text,
        [
            "live demo",
            "demo:",
            "deployed",
            "vercel.app",
            "streamlit.app",
            "github.com/",
        ],
    ):
        score += 2
        notes.append("Project or deployment evidence was detected.")

    return min(score, 10), notes


def _score_achievements(profile: dict[str, Any]) -> tuple[int, list[str]]:
    """Score measurable outcomes and action verbs."""
    achievements = profile["achievements"]
    action_verbs = profile["action_verbs"]

    score = 0
    notes: list[str] = []

    achievement_count = len(achievements)
    action_count = len(action_verbs)

    if achievement_count >= 5:
        score += 6
    elif achievement_count >= 3:
        score += 5
    elif achievement_count == 2:
        score += 4
    elif achievement_count == 1:
        score += 2

    if action_count >= 10:
        score += 4
    elif action_count >= 6:
        score += 3
    elif action_count >= 3:
        score += 2
    elif action_count > 0:
        score += 1

    if achievement_count:
        notes.append(
            f"{achievement_count} measurable achievement statement(s) were detected."
        )
    else:
        notes.append(
            "Add measurable results such as accuracy, sample count, performance "
            "improvement, user count, or delivery time."
        )

    if action_count >= 5:
        notes.append("The resume uses strong action verbs.")
    else:
        notes.append(
            "Use stronger verbs such as developed, implemented, optimized, "
            "evaluated, deployed, or automated."
        )

    return min(score, 10), notes


def _score_ats(profile: dict[str, Any]) -> tuple[int, list[str]]:
    """Score ATS structure and general readability."""
    text = profile["text"]
    lowered = text.lower()
    sections = profile["sections"]
    statistics = profile["statistics"]
    contact = profile["contact"]

    score = 0
    notes: list[str] = []

    important_sections = [
        "Education",
        "Experience",
        "Projects",
        "Technical Skills",
    ]
    section_count = sum(sections.get(section, False) for section in important_sections)

    score += section_count

    word_count = statistics["word_count"]

    if 350 <= word_count <= 900:
        score += 2
        notes.append("Resume length is suitable for an entry-level technical CV.")
    elif 220 <= word_count <= 1100:
        score += 1
    elif word_count < 220:
        notes.append("The resume may be too short to demonstrate enough evidence.")
    else:
        notes.append("The resume may be too long and should be condensed.")

    if contact.get("has_email") and contact.get("has_phone"):
        score += 2
    elif contact.get("has_email") or contact.get("has_phone"):
        score += 1

    average_sentence_length = statistics["average_sentence_length"]

    if 7 <= average_sentence_length <= 28:
        score += 1
    else:
        notes.append("Some sentences may be too short or too long for easy scanning.")

    first_person_count = len(
        re.findall(r"\b(i|me|my|mine|myself)\b", lowered, flags=re.IGNORECASE)
    )

    if first_person_count <= 3:
        score += 1
    else:
        notes.append(
            "Reduce first-person language and use concise achievement statements."
        )

    missing_sections = [
        section
        for section in important_sections
        if not sections.get(section, False)
    ]

    if missing_sections:
        notes.append(
            "Missing or unclear ATS sections: " + ", ".join(missing_sections)
        )

    return min(score, 10), notes


def _score_professional_identity(
    profile: dict[str, Any],
) -> tuple[int, list[str]]:
    """Score professional identity and contact completeness."""
    text = profile["text"].lower()
    contact = profile["contact"]
    sections = profile["sections"]

    score = 0
    notes: list[str] = []

    if contact.get("has_email"):
        score += 1

    if contact.get("has_phone"):
        score += 1

    if contact.get("has_linkedin"):
        score += 1

    if contact.get("has_github"):
        score += 1

    if sections.get("Professional Summary") or _contains_any(
        text,
        [
            "computer engineering student",
            "computer engineer",
            "software developer",
            "machine learning engineer",
            "data scientist",
            "software engineer",
        ],
    ):
        score += 1
        notes.append("A professional identity or career direction was detected.")
    else:
        notes.append(
            "Add a short professional summary or a clear professional title."
        )

    return min(score, 5), notes


def get_profile_level(score: int) -> str:
    """Convert numerical score into a readable profile level."""
    if score >= 85:
        return "Excellent Entry-Level Resume"
    if score >= 70:
        return "Strong Entry-Level Resume"
    if score >= 55:
        return "Developing Technical Resume"
    if score >= 40:
        return "Basic Technical Resume"
    return "Needs Significant Improvement"


def _build_strengths(
    category_scores: dict[str, int],
    category_notes: dict[str, list[str]],
) -> list[str]:
    """Create strengths from high-scoring categories."""
    strengths: list[str] = []

    for category, score in category_scores.items():
        maximum = CATEGORY_MAX_SCORES[category]
        ratio = score / maximum if maximum else 0

        if ratio >= 0.75:
            if category == "Technical Skills":
                strengths.append("Strong and diverse technical skill profile.")
            elif category == "Projects":
                strengths.append("Project portfolio demonstrates practical experience.")
            elif category == "Experience & Internships":
                strengths.append("Relevant professional or internship experience.")
            elif category == "Education":
                strengths.append("Education information is clearly presented.")
            elif category == "GitHub & Portfolio":
                strengths.append("Strong professional and project links.")
            elif category == "Measurable Achievements":
                strengths.append("Good use of measurable outcomes and action verbs.")
            elif category == "ATS Structure & Readability":
                strengths.append("Resume structure is ATS-friendly and readable.")
            elif category == "Professional Identity":
                strengths.append("Professional identity and contact details are clear.")

    for notes in category_notes.values():
        for note in notes:
            if (
                "detected" in note.lower()
                or "strong" in note.lower()
                or "suitable" in note.lower()
            ):
                strengths.append(note)

    return list(dict.fromkeys(strengths))[:8]


def _build_recommendations(
    category_scores: dict[str, int],
    profile: dict[str, Any],
) -> list[str]:
    """Generate prioritized recommendations."""
    recommendations: list[str] = []

    ratios = {
        category: score / CATEGORY_MAX_SCORES[category]
        for category, score in category_scores.items()
    }

    lowest_categories = sorted(ratios, key=ratios.get)

    for category in lowest_categories:
        if category == "Technical Skills" and ratios[category] < 0.65:
            recommendations.append(
                "Show where and how your technical skills were used in projects "
                "or internships instead of listing them only as keywords."
            )

        elif category == "Projects" and ratios[category] < 0.65:
            recommendations.append(
                "Add two or more clearly explained projects with your role, "
                "technologies, implementation details, and measurable outcomes."
            )

        elif category == "Experience & Internships" and ratios[category] < 0.65:
            recommendations.append(
                "Describe internship, freelance, volunteer, or team experience "
                "using concise action-oriented bullet points."
            )

        elif category == "Education" and ratios[category] < 0.65:
            recommendations.append(
                "Clearly include your degree, university, expected graduation "
                "date, and relevant Computer Engineering coursework."
            )

        elif category == "GitHub & Portfolio" and ratios[category] < 0.65:
            recommendations.append(
                "Add GitHub, LinkedIn, live demo, or portfolio links where available."
            )

        elif category == "Measurable Achievements" and ratios[category] < 0.65:
            recommendations.append(
                "Add measurable outcomes such as accuracy, dataset size, "
                "performance gain, number of modules, or project delivery time."
            )

        elif category == "ATS Structure & Readability" and ratios[category] < 0.65:
            recommendations.append(
                "Use standard headings such as Education, Experience, Projects, "
                "and Technical Skills with short bullet points."
            )

        elif category == "Professional Identity" and ratios[category] < 0.65:
            recommendations.append(
                "Add a clear professional title and a concise two-to-three-line summary."
            )

    if not profile["sections"].get("Professional Summary", False):
        recommendations.append(
            "Add a tailored professional summary highlighting your strongest "
            "technical direction and current career objective."
        )

    if not profile["achievements"]:
        recommendations.append(
            "Rewrite at least three project or experience bullets with numerical results."
        )

    return list(dict.fromkeys(recommendations))[:8]


def score_computer_engineering_resume(
    profile: dict[str, Any],
) -> dict[str, Any]:
    """
    Score a resume against an explainable 100-point Computer Engineering rubric.
    """
    scoring_functions = {
        "Technical Skills": _score_technical_skills,
        "Projects": _score_projects,
        "Experience & Internships": _score_experience,
        "Education": _score_education,
        "GitHub & Portfolio": _score_portfolio,
        "Measurable Achievements": _score_achievements,
        "ATS Structure & Readability": _score_ats,
        "Professional Identity": _score_professional_identity,
    }

    category_scores: dict[str, int] = {}
    category_notes: dict[str, list[str]] = {}

    for category, function in scoring_functions.items():
        score, notes = function(profile)
        category_scores[category] = score
        category_notes[category] = notes

    total_score = sum(category_scores.values())

    return {
        "total_score": total_score,
        "profile_level": get_profile_level(total_score),
        "category_scores": category_scores,
        "category_max_scores": CATEGORY_MAX_SCORES,
        "category_notes": category_notes,
        "strengths": _build_strengths(category_scores, category_notes),
        "recommendations": _build_recommendations(category_scores, profile),
    }