"""Package HireSense AI as an agent skill (SKILL.md format).

Creates ``dist/hiresense-skill.zip`` with SKILL.md at the root and the
dependency-free analysis engine under ``scripts/``. The zip works with
Claude Code, Codex, Cursor and other agents that support SKILL.md skills,
and can be uploaded to skill marketplaces such as Agensi.

    python build_skill.py
"""

from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
ZIP_PATH = DIST / "hiresense-skill.zip"

ENGINE_MODULES = [
    "analyzer.py",
    "cli.py",
    "report_generator.py",
    "resume_parser.py",
    "scoring.py",
    "skill_database.py",
]

ENTRYPOINT = '''"""HireSense skill entry point. See SKILL.md for usage."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "hiresense_engine"))

from cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
'''


def build() -> Path:
    DIST.mkdir(exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(ROOT / "skill" / "SKILL.md", "SKILL.md")
        zf.write(ROOT / "LICENSE", "LICENSE")
        zf.writestr("scripts/hiresense.py", ENTRYPOINT)
        for module in ENGINE_MODULES:
            zf.write(ROOT / module, f"scripts/hiresense_engine/{module}")
        for sample in ("sample_resume.txt", "sample_job_description.txt"):
            zf.write(ROOT / "data" / sample, f"references/{sample}")
    return ZIP_PATH


if __name__ == "__main__":
    path = build()
    print(f"Built {path.relative_to(ROOT)} ({path.stat().st_size / 1024:.1f} KB)")
