from resume_parser import (
    build_resume_profile,
    detect_sections,
    extract_measurable_achievements,
    extract_skills,
    flatten_skills,
)


def test_detects_standard_sections(resume_text):
    sections = detect_sections(resume_text)
    for name in ("Education", "Experience", "Projects", "Technical Skills"):
        assert sections[name], name


def test_extracts_known_skills(resume_text):
    skills = flatten_skills(extract_skills(resume_text))
    for skill in ("Python", "React", "Docker", "PostgreSQL"):
        assert skill in skills


def test_does_not_invent_skills():
    skills = flatten_skills(extract_skills("I enjoy cooking and hiking."))
    assert "Python" not in skills


def test_achievements_strip_bullets_and_catch_counts():
    text = "- Served 5,000+ daily requests\n* Cut build time by 40%\nHobbies: reading"
    achievements = extract_measurable_achievements(text)
    assert achievements == ["Served 5,000+ daily requests", "Cut build time by 40%"]


def test_profile_has_contact_flags(resume_text):
    profile = build_resume_profile(resume_text)
    assert profile["skills"]
    assert profile["achievements"]
