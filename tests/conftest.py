import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session")
def resume_text() -> str:
    return (ROOT / "data" / "sample_resume.txt").read_text(encoding="utf-8")


@pytest.fixture(scope="session")
def job_text() -> str:
    return (ROOT / "data" / "sample_job_description.txt").read_text(encoding="utf-8")
