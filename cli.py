"""Command-line interface for HireSense AI.

Runs the same analysis as the Streamlit app without a browser.

Examples
--------
    python cli.py review --resume data/sample_resume.txt
    python cli.py match --resume cv.pdf --job job.txt --format json
    python cli.py match --resume cv.pdf --job-text "We need a React developer..."

By default the resume-job match uses a dependency-free TF-IDF similarity.
Pass ``--semantic`` to use Sentence-BERT (requires sentence-transformers).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from analyzer import analyze_resume_for_job, analyze_standalone_resume
from report_generator import generate_json_report, generate_text_report
from resume_parser import extract_text_from_uploaded_file


class _LocalFile:
    """Adapter so local files can reuse the upload-based text extractor."""

    def __init__(self, path: Path) -> None:
        self.name = path.name
        self._path = path

    def getvalue(self) -> bytes:
        return self._path.read_bytes()


def read_document(path: str) -> str:
    file_path = Path(path)
    if not file_path.is_file():
        raise ValueError(f"File not found: {path}")
    if file_path.suffix.lower() not in {".pdf", ".txt"}:
        # Treat any other extension (e.g. .md) as plain text.
        return file_path.read_text(encoding="utf-8", errors="replace")
    return extract_text_from_uploaded_file(_LocalFile(file_path))


def render(result: dict[str, Any], output_format: str) -> str:
    if output_format == "json":
        return generate_json_report(result)
    if output_format == "text":
        return generate_text_report(result)
    raise ValueError(f"Unknown format: {output_format}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hiresense",
        description="Explainable resume analysis: CV review and resume-job matching.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    review = sub.add_parser("review", help="Score a CV on the 100-point rubric.")
    review.add_argument("--resume", required=True, help="Resume file (.pdf, .txt, .md).")

    match = sub.add_parser("match", help="Score how well a CV fits a job description.")
    match.add_argument("--resume", required=True, help="Resume file (.pdf, .txt, .md).")
    job = match.add_mutually_exclusive_group(required=True)
    job.add_argument("--job", help="Job description file.")
    job.add_argument("--job-text", help="Job description as a string.")
    match.add_argument(
        "--semantic",
        action="store_true",
        help="Use Sentence-BERT embeddings instead of TF-IDF (slower, needs torch).",
    )

    for sp in (review, match):
        sp.add_argument(
            "--format",
            choices=["text", "json"],
            default="text",
            help="Output format (default: text).",
        )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        resume_text = read_document(args.resume)
        if args.command == "review":
            result = analyze_standalone_resume(resume_text)
        else:
            job_text = args.job_text if args.job_text else read_document(args.job)
            model = None
            if args.semantic:
                from analyzer import load_embedding_model

                model = load_embedding_model()
            result = analyze_resume_for_job(model, resume_text, job_text)
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1

    print(render(result, args.format))
    return 0


if __name__ == "__main__":
    sys.exit(main())
