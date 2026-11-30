import json
import subprocess
import sys
import zipfile

import build_skill
from cli import main

from conftest import ROOT

RESUME = str(ROOT / "data" / "sample_resume.txt")
JOB = str(ROOT / "data" / "sample_job_description.txt")


def test_cli_review_json(capsys):
    assert main(["review", "--resume", RESUME, "--format", "json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["analysis_type"] == "standalone_cv_review"
    assert "overall_cv_score" in report


def test_cli_match_text(capsys):
    assert main(["match", "--resume", RESUME, "--job", JOB]) == 0
    assert "Overall Match Score" in capsys.readouterr().out


def test_cli_missing_file(capsys):
    assert main(["review", "--resume", "nope.txt"]) == 1


def test_skill_zip_runs_standalone(tmp_path):
    zip_path = build_skill.build()
    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
        assert "SKILL.md" in names
        skill_md = zf.read("SKILL.md").decode()
        assert skill_md.startswith("---\nname: ")
        assert "\ndescription: " in skill_md.split("---")[1]
        zf.extractall(tmp_path)

    out = subprocess.run(
        [sys.executable, "-I", "scripts/hiresense.py", "match",
         "--resume", "references/sample_resume.txt",
         "--job", "references/sample_job_description.txt", "--format", "json"],
        cwd=tmp_path, capture_output=True, text=True, check=True,
    )
    assert json.loads(out.stdout)["similarity_method"] == "tf-idf"
