# HireSense AI

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web_App-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Sentence Transformers](https://img.shields.io/badge/NLP-Sentence--BERT-6C63FF)](https://www.sbert.net/)
[![Tests](https://github.com/alitopraktug/hiresense-ai/actions/workflows/tests.yml/badge.svg)](https://github.com/alitopraktug/hiresense-ai/actions/workflows/tests.yml)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**HireSense AI** is an explainable NLP application for semantic resume analysis.

It evaluates how well a resume matches a job description and can also review a Computer Engineering CV independently using a transparent 100-point scoring rubric.

Unlike basic keyword matchers, HireSense AI combines **Sentence-BERT embeddings**, **cosine similarity**, structured skill extraction, CV section detection, measurable-achievement analysis, and weighted scoring.

---

## Core Features

### Resume–Job Compatibility

- Upload a resume as PDF or TXT
- Paste a job description
- Generate Sentence-BERT document embeddings
- Calculate semantic similarity
- Detect required, matched, missing, and additional skills
- Measure category-based skill coverage
- Generate an explainable overall match score
- Produce ethical, job-specific improvement recommendations

### Computer Engineering CV Review

- Review a CV without a job description
- Score it from 0 to 100
- Evaluate technical skills, projects, internships, education, portfolio links, achievements, ATS structure, and professional identity
- Detect standard CV sections
- Identify action verbs and measurable outcomes
- Estimate career alignment from evidence found in the CV
- Generate prioritized recommendations

### Reports and Visual Analysis

- Interactive Plotly score charts
- Technical skill breakdowns
- Career-alignment results
- Resume strengths and improvement areas
- JSON, TXT, and CSV report downloads
- Privacy-safe exports that exclude full resume text and direct contact details

---

## Analysis Modes

### 1. Resume–Job Compatibility

When technical requirements can be extracted from the job description, the final score is calculated using:

| Component | Weight |
|---|---:|
| Semantic similarity | 45% |
| Required skill coverage | 35% |
| Resume structure | 10% |
| Content quality | 10% |

If the job description does not contain recognizable structured skills, the system places more weight on semantic similarity instead of applying an artificial skill penalty.

### 2. Standalone Computer Engineering CV Review

The standalone review uses the following rubric:

| Category | Maximum Score |
|---|---:|
| Technical Skills | 20 |
| Projects | 20 |
| Experience & Internships | 15 |
| Education | 10 |
| GitHub & Portfolio | 10 |
| Measurable Achievements | 10 |
| ATS Structure & Readability | 10 |
| Professional Identity | 5 |
| **Total** | **100** |

The rubric is designed for Computer Engineering students, new graduates, and entry-level technical candidates.

---

## NLP Pipeline

```text
Resume PDF or TXT
        ↓
Text Extraction and Normalization
        ↓
Section, Contact and Skill Detection
        ↓
Sentence-BERT Document Embeddings
        ↓
Cosine Similarity
        ↓
Skill-Gap and Evidence Analysis
        ↓
Explainable Weighted Scoring
        ↓
Visual Results and Downloadable Reports
```

The semantic matching model is:

```text
sentence-transformers/all-MiniLM-L6-v2
```

Long documents are divided into smaller chunks. Each chunk is embedded separately, and the normalized chunk representations are averaged to create one document-level embedding.

---

## Career Alignment

HireSense AI estimates which technical career profiles are most strongly supported by the skills demonstrated in the CV.

Current career profiles include:

- Machine Learning Engineer
- Data Scientist
- NLP Engineer
- Computer Vision Engineer
- Backend Developer
- Frontend Developer
- Full-Stack Developer
- Cybersecurity Analyst
- DevOps Engineer
- Embedded Systems Engineer

Career-alignment results represent evidence found in the resume. They are not hiring decisions and do not measure a candidate's personal potential.

---

## Technologies

- Python
- Streamlit
- Sentence Transformers
- PyTorch
- Scikit-learn
- Pandas
- NumPy
- Plotly
- PyPDF

---

## Project Structure

```text
hiresense-ai/
│
├── app.py                  # Streamlit web interface
├── cli.py                  # Command-line interface
├── build_skill.py          # Packages the agent skill zip
├── analyzer.py             # Semantic matching and career analysis
├── resume_parser.py        # PDF/TXT parsing and resume extraction
├── skill_database.py       # Skills, sections and career profiles
├── scoring.py              # Explainable 100-point scoring engine
├── report_generator.py     # JSON, TXT and CSV report generation
├── skill/SKILL.md          # Agent skill definition
├── data/                   # Sample resume and job description
├── tests/                  # pytest suite
├── .github/workflows/      # CI: tests + skill build
├── requirements.txt
├── requirements-dev.txt
├── README.md
├── LICENSE
└── .gitignore
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/alitopraktug/hiresense-ai.git
cd hiresense-ai
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Activate it on macOS or Linux:

```bash
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

---

## Run the Application

```bash
streamlit run app.py
```

Open the local address shown in the terminal, usually:

```text
http://localhost:8501
```

The Sentence Transformer model is downloaded during the first resume–job analysis and then cached by Streamlit.

---

## Command-Line Usage

The analysis engine also runs without the web interface. The CLI needs no ML
dependencies: resume–job similarity falls back to a deterministic TF-IDF
cosine score unless `--semantic` is passed.

```bash
# 100-point CV review
python cli.py review --resume data/sample_resume.txt

# Resume–job match, JSON output
python cli.py match --resume data/sample_resume.txt --job data/sample_job_description.txt --format json

# Use Sentence-BERT instead of TF-IDF
python cli.py match --resume cv.pdf --job job.txt --semantic
```

---

## Use as an AI Agent Skill

HireSense ships as a [SKILL.md](skill/SKILL.md) skill for AI coding agents
such as Claude Code, Codex and Cursor. The agent runs the scoring engine and
turns the results into concrete, resume-specific advice.

Build the package:

```bash
python build_skill.py   # -> dist/hiresense-skill.zip
```

Unzip it into your agent's skills directory (for Claude Code:
`~/.claude/skills/hiresense-resume-analyzer/`) and ask, for example:
*"Review my CV at ~/cv.pdf"* or *"How well does my resume fit this job posting?"*

The skill uses only the Python standard library (plus `pypdf` for PDF resumes).
Every CI run also builds the zip as a downloadable artifact.

---

## Testing

```bash
pip install -r requirements-dev.txt
pytest -q
```

Tests cover parsing, the scoring rubric, resume–job matching, the CLI, and the
packaged skill running in isolation.

---

## Requirements

```text
streamlit
sentence-transformers
torch
scikit-learn
pandas
numpy
plotly
pypdf
```

---

## Supported Files

- Text-based PDF resumes
- TXT resumes
- Pasted resume text

Image-only or scanned PDFs require OCR and may not produce extractable text.

---

## Explainability

HireSense AI does not return an unexplained AI score.

The application exposes:

- Semantic similarity
- Required skill coverage
- Category-level skill matches
- Detected and missing CV sections
- Technical evidence
- Action verbs
- Measurable achievements
- Rubric category scores
- Career-profile evidence
- Prioritized recommendations

This makes the output easier to understand, verify, and improve.

---

## Privacy and Responsible Use

- Resume content is processed during the active application session.
- Exported reports exclude full resume text, email addresses, and phone numbers.
- The system does not score candidates based on name, age, gender, photograph, location, or university prestige.
- Missing skills should only be added to a CV when the candidate has genuine experience with them.
- Results should not be used as the sole basis for hiring, rejection, or career decisions.

---

## Limitations

- Skill detection is based on a curated technical vocabulary.
- Career alignment depends on evidence explicitly written in the CV.
- PDF extraction may not preserve complex multi-column layouts perfectly.
- Image-only PDFs are not supported without OCR.
- Semantic similarity does not guarantee actual job performance.
- The application does not verify GitHub repositories or external portfolio quality.

---

## Future Improvements

- DOCX resume support
- OCR support for scanned resumes
- Role-specific scoring profiles
- Multilingual resume analysis
- Configurable scoring weights
- GitHub portfolio quality analysis
- Model comparison experiments
- Streamlit Community Cloud deployment

---

## Educational Purpose

HireSense AI is an educational portfolio project demonstrating:

- Transformer-based NLP
- Semantic document similarity
- Explainable scoring systems
- Rule-based information extraction
- Data visualization
- Modular Python architecture
- Streamlit application development

---

## Author

**Ali Toprak Tuğtekin**

- GitHub: [alitopraktug](https://github.com/alitopraktug)
- Project: `HireSense AI`

---

## License

This project is licensed under the MIT License.
