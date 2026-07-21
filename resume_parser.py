"""Utilities for extracting and analyzing resume text."""

from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Any

from pypdf import PdfReader

from skill_database import ACTION_VERBS, SECTION_ALIASES, SKILL_CATEGORIES


def extract_text_from_uploaded_file(uploaded_file: Any) -> str:
    """
    Extract text from an uploaded PDF or TXT file.

    Parameters
    ----------
    uploaded_file:
        Streamlit UploadedFile or another object exposing name/getvalue.

    Returns
    -------
    str
        Extracted text.

    Raises
    ------
    ValueError
        If the file type is unsupported or text cannot be extracted.
    """
    if uploaded_file is None:
        raise ValueError("No resume file was provided.")

    file_name = getattr(uploaded_file, "name", "resume.txt")
    extension = Path(file_name).suffix.lower()

    try:
        raw_bytes = uploaded_file.getvalue()
    except AttributeError as exc:
        raise ValueError("The uploaded file could not be read.") from exc

    if extension == ".pdf":
        return _extract_pdf_text(raw_bytes)

    if extension == ".txt":
        return _decode_text_file(raw_bytes)

    raise ValueError("Unsupported file type. Please upload a PDF or TXT file.")


def _extract_pdf_text(raw_bytes: bytes) -> str:
    """Extract text from PDF bytes."""
    try:
        reader = PdfReader(io.BytesIO(raw_bytes))

        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception as exc:
                raise ValueError(
                    "The PDF is password-protected and cannot be analyzed."
                ) from exc

        page_texts: list[str] = []

        for page in reader.pages:
            text = page.extract_text() or ""
            if text.strip():
                page_texts.append(text)

        combined_text = "\n".join(page_texts).strip()

        if not combined_text:
            raise ValueError(
                "No selectable text was found in the PDF. "
                "The file may be scanned or image-based."
            )

        return combined_text

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(
            "The PDF could not be processed. Please verify that it is valid."
        ) from exc


def _decode_text_file(raw_bytes: bytes) -> str:
    """Decode TXT content using common encodings."""
    for encoding in ("utf-8", "utf-8-sig", "cp1254", "latin-1"):
        try:
            text = raw_bytes.decode(encoding)
            if text.strip():
                return text
        except UnicodeDecodeError:
            continue

    raise ValueError("The TXT file could not be decoded.")


def normalize_text(text: str) -> str:
    """Normalize whitespace while preserving line structure."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def normalize_for_matching(text: str) -> str:
    """Create a lowercase text representation for keyword matching."""
    normalized = text.lower()
    normalized = normalized.replace("–", "-").replace("—", "-")
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized.strip()


def detect_sections(text: str) -> dict[str, bool]:
    """Detect standard resume sections."""
    lines = [
        re.sub(r"[^a-zA-ZçğıöşüÇĞİÖŞÜ\s&]", "", line).strip().lower()
        for line in text.splitlines()
        if line.strip()
    ]

    detected: dict[str, bool] = {}

    for section, aliases in SECTION_ALIASES.items():
        found = False

        for line in lines:
            if any(_is_section_heading(line, alias) for alias in aliases):
                found = True
                break

        detected[section] = found

    return detected


def _is_section_heading(line: str, alias: str) -> bool:
    """Check whether a line resembles a section heading."""
    line = line.strip().lower()
    alias = alias.strip().lower()

    if line == alias:
        return True

    if line in {
        f"{alias} section",
        f"{alias} & activities",
        f"{alias} and activities",
    }:
        return True

    return len(line) <= len(alias) + 4 and alias in line


def extract_contact_information(text: str) -> dict[str, Any]:
    """Extract common contact and professional-profile information."""
    email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"

    phone_pattern = (
        r"(?<!\d)"
        r"(?:\+?\d{1,3}[\s().-]?)?"
        r"(?:\(?\d{3}\)?[\s.-]?)"
        r"\d{3}[\s.-]?\d{2}[\s.-]?\d{2}"
        r"(?!\d)"
    )

    linkedin_pattern = (
        r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9\-_%]+/?"
    )

    github_pattern = (
        r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9\-_.]+/?"
    )

    emails = list(dict.fromkeys(re.findall(email_pattern, text)))
    phones = list(dict.fromkeys(re.findall(phone_pattern, text)))
    linkedin_links = list(
        dict.fromkeys(re.findall(linkedin_pattern, text, flags=re.IGNORECASE))
    )
    github_links = list(
        dict.fromkeys(re.findall(github_pattern, text, flags=re.IGNORECASE))
    )

    return {
        "emails": emails,
        "phones": [phone.strip() for phone in phones],
        "linkedin": linkedin_links,
        "github": github_links,
        "has_email": bool(emails),
        "has_phone": bool(phones),
        "has_linkedin": bool(linkedin_links),
        "has_github": bool(github_links),
    }


def extract_skills(text: str) -> dict[str, list[str]]:
    """Extract skills grouped by category."""
    normalized_text = normalize_for_matching(text)
    results: dict[str, list[str]] = {}

    for category, skills in SKILL_CATEGORIES.items():
        detected_skills: list[str] = []

        for canonical_name, aliases in skills.items():
            if any(
                _contains_keyword(normalized_text, alias)
                for alias in [canonical_name, *aliases]
            ):
                detected_skills.append(canonical_name)

        results[category] = sorted(set(detected_skills))

    return results


def flatten_skills(skills_by_category: dict[str, list[str]]) -> list[str]:
    """Flatten categorized skills into one unique sorted list."""
    skills = {
        skill
        for category_skills in skills_by_category.values()
        for skill in category_skills
    }
    return sorted(skills)


def _contains_keyword(text: str, keyword: str) -> bool:
    """
    Detect keywords while avoiding simple substring false positives.

    Examples:
    - Prevents 'R' from matching every word containing the letter r.
    - Supports special skills such as C++, C#, .NET and CI/CD.
    """
    keyword = keyword.lower().strip()

    escaped = re.escape(keyword)

    if re.fullmatch(r"[a-z0-9 ]+", keyword):
        pattern = rf"(?<!\w){escaped}(?!\w)"
    else:
        pattern = rf"(?<![a-z0-9]){escaped}(?![a-z0-9])"

    return re.search(pattern, text, flags=re.IGNORECASE) is not None


def detect_action_verbs(text: str) -> list[str]:
    """Return action verbs found in the resume."""
    normalized_text = normalize_for_matching(text)

    found = [
        verb
        for verb in ACTION_VERBS
        if _contains_keyword(normalized_text, verb)
    ]

    return sorted(set(found))


def extract_measurable_achievements(text: str) -> list[str]:
    """Find lines that contain measurable outcomes or technical metrics."""
    achievement_patterns = [
        r"\b\d+(?:\.\d+)?\s?%",
        r"\b\d+\s?(?:samples|records|rows|users|clients|models|modules)\b",
        r"\b\d+(?:-|\s)?fold\b",
        r"\b(?:increased|improved|reduced|decreased|achieved)\b.*?\b\d+",
        r"\b\d+(?:\.\d+)?\s?(?:seconds?|minutes?|hours?|days?)\b",
        r"\baccuracy\b.*?\b\d+(?:\.\d+)?",
        r"\bf1(?:-score)?\b.*?\b\d+(?:\.\d+)?",
    ]

    results: list[str] = []

    for raw_line in text.splitlines():
        line = raw_line.strip()

        if len(line) < 8:
            continue

        if any(
            re.search(pattern, line, flags=re.IGNORECASE)
            for pattern in achievement_patterns
        ):
            results.append(line)

    return list(dict.fromkeys(results))[:15]


def calculate_text_statistics(text: str) -> dict[str, int | float]:
    """Calculate basic resume text statistics."""
    words = re.findall(r"\b[\w+#.-]+\b", text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    sentences = [
        sentence.strip()
        for sentence in re.split(r"[.!?]+", text)
        if sentence.strip()
    ]

    average_sentence_length = (
        round(len(words) / len(sentences), 2) if sentences else 0.0
    )

    return {
        "word_count": len(words),
        "line_count": len(lines),
        "sentence_count": len(sentences),
        "average_sentence_length": average_sentence_length,
    }


def build_resume_profile(text: str) -> dict[str, Any]:
    """Run all rule-based resume extraction operations."""
    cleaned_text = normalize_text(text)
    categorized_skills = extract_skills(cleaned_text)

    return {
        "text": cleaned_text,
        "sections": detect_sections(cleaned_text),
        "contact": extract_contact_information(cleaned_text),
        "skills_by_category": categorized_skills,
        "skills": flatten_skills(categorized_skills),
        "action_verbs": detect_action_verbs(cleaned_text),
        "achievements": extract_measurable_achievements(cleaned_text),
        "statistics": calculate_text_statistics(cleaned_text),
    }