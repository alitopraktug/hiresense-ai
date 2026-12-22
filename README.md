# HireSense AI

[![Tests](https://github.com/alitopraktug/hiresense-ai/actions/workflows/tests.yml/badge.svg)](https://github.com/alitopraktug/hiresense-ai/actions/workflows/tests.yml)

Compares a CV with a job description, or reviews a CV on its own, and shows how every point was given. Works as a web app, on the command line and as a skill for AI coding agents.

```text
$ python cli.py match --resume data/sample_resume.txt --job data/sample_job_description.txt

Overall Match Score: 60.83/100
Semantic Similarity: 31.58/100
Required Skill Coverage: 77.78/100
Resume Structure: 100.0/100
Content Quality: 94.0/100

MISSING OR UNCLEAR JOB SKILLS
Communication, Django, Kubernetes, Redis
```

(Shortened output for the sample files in `data/`.)

## How the score is made

**CV against a job**

| Part | Weight |
|---|---:|
| Semantic similarity | 45% |
| Required skills found | 35% |
| Structure of the CV | 10% |
| Quality of the content | 10% |

**CV on its own**

| Part | Points |
|---|---:|
| Technical skills | 20 |
| Projects | 20 |
| Experience and internships | 15 |
| Education, GitHub and portfolio, measurable achievements, structure | 10 each |
| Professional identity | 5 |

Similarity compares embeddings of both texts (`all-MiniLM-L6-v2`); long texts are split and averaged. Without the model, the command line uses TF-IDF instead. If no known skill is found in the job description, similarity counts more and nobody loses points for it.

## Run

```bash
git clone https://github.com/alitopraktug/hiresense-ai.git
cd hiresense-ai
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt       # Windows: .venv\Scripts\python
.venv/bin/python -m streamlit run app.py                  # http://localhost:8501
```

The command line needs no machine learning packages:

```bash
python cli.py review --resume data/sample_resume.txt
python cli.py match --resume cv.pdf --job job.txt --semantic --format json   # with embeddings
```

As a skill for agents such as Claude Code: `python build_skill.py` creates `dist/hiresense-skill.zip`, which goes into the agent's skills folder. See [SKILL.md](skill/SKILL.md).

Tests: `pip install -r requirements-dev.txt`, then `pytest -q`.

## Structure

| File | Responsibility |
|---|---|
| `resume_parser.py` | Text from PDF or TXT, sections, contact details |
| `skill_database.py` | Known skills, sections and career profiles |
| `analyzer.py`, `scoring.py` | Similarity, skill gaps and the scores |
| `report_generator.py` | JSON, TXT and CSV reports |
| `app.py`, `cli.py` | Web app and command line |

## Privacy

Exported reports leave out the full CV, mail addresses and phone numbers. Name, age, gender, photo, location and the reputation of a university are not scored.

## Limits

- The weights are my own choice. They were never compared with real hiring decisions, so a score is a hint for improving a CV and no basis for choosing people.
- Skills are found with a fixed word list. A skill that is not on it is missed.
- Scanned PDFs and complicated layouts are not read properly.

**Built with:** Python, Sentence Transformers, scikit-learn, Streamlit, Plotly, pypdf, pytest

## Author

[Ali Toprak Tuğtekin](https://github.com/alitopraktug), final-year Computer Engineering student. [MIT License](LICENSE)
