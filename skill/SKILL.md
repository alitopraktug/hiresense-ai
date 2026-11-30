---
name: hiresense-resume-analyzer
description: Explainable resume analysis for tech roles. Scores a CV on a transparent 100-point rubric (skills, projects, experience, education, portfolio, measurable achievements, ATS structure, professional identity) and scores resume-to-job fit with skill-gap analysis. Use when the user asks to review, score, or improve a resume/CV, or to check how well a resume matches a job description or posting.
---

# HireSense Resume Analyzer

Deterministic, explainable resume scoring for software and computer engineering
roles. The bundled script does the measurement; you interpret the results and
write the advice.

## When to use

- "Review / score / improve my CV" → **review** mode
- "How well does my resume fit this job?" or a job posting is provided → **match** mode
- The user wants to compare one resume against several postings → run **match** once per posting and rank by `overall_match_score`

## Requirements

Python 3.9+. No third-party packages are needed for TXT/MD resumes.
PDF resumes need `pypdf` (`pip install pypdf`). If it is missing and the user
gave a PDF, install it or ask the user for a text version.

## Running the analysis

All commands run from this skill's directory.

Review a CV against the 100-point rubric:

```bash
python scripts/hiresense.py review --resume /path/to/cv.pdf --format json
```

Score resume-job fit (job from a file or inline text):

```bash
python scripts/hiresense.py match --resume /path/to/cv.pdf --job /path/to/job.txt --format json
python scripts/hiresense.py match --resume /path/to/cv.pdf --job-text "<pasted job description>" --format json
```

If the user pasted the resume itself into the chat, write it to a temporary
`.txt` file first. If a job posting is only available as a URL, fetch the page,
extract the posting text, and pass it with `--job-text`.

Use `--format text` instead of `json` if you want a human-readable report to
show as-is.

## Reading the output

Both modes include `detected_sections`, `detected_skills`, `skills_by_category`,
`measurable_achievements`, `strengths` and `recommendations`.

**review** adds `overall_cv_score` (0-100), `profile_level`, `primary_direction`,
per-category `category_scores` with `category_max_scores` and `category_notes`,
and `career_alignment` (which tech career paths the CV's skills point to).

Rubric weights: Technical Skills 20, Projects 20, Experience & Internships 15,
Education 10, GitHub & Portfolio 10, Measurable Achievements 10,
ATS Structure & Readability 10, Professional Identity 5.

**match** adds `overall_match_score`, `match_level`, `matched_skills`,
`missing_skills`, `additional_resume_skills`, `job_category_matches`, the
component scores (`semantic_similarity_score`, `required_skill_coverage_score`,
`resume_structure_score`, `content_quality_score`), and the standalone CV
review as `standalone_cv_score` and `standalone_category_scores`.

Weighting when the job lists technical skills:
similarity 45%, required-skill coverage 35%, resume structure 10%,
content quality 10%.

`semantic_similarity_score` here is a TF-IDF text similarity (`similarity_method: tf-idf`).
It underrates resumes that describe the same work in different words, so
weigh skill coverage and your own reading of both documents more than this
single number.

## How to respond to the user

1. Lead with the score and level in one line.
2. Explain the 2-3 biggest drivers, citing the category scores or missing skills.
3. Give concrete, prioritized fixes. Turn each recommendation into an example
   rewrite using the user's own bullet points where possible.
4. For missing skills, separate "add it if you genuinely have it" from
   "learn it". Never suggest claiming skills the candidate does not have or
   keyword-stuffing.

The scores are a heuristic signal, not a hiring decision. Say so if the user
treats them as one.

## Privacy

The analysis runs locally. Reports exclude full resume text and direct
contact details. Don't paste the user's contact information back into the
chat unless they ask.
