# ---
# domain: D-Governance
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_base_requirements_use_python_frontmatter_distribution() -> None:
    base_requirements = (REPO_ROOT / "requirements" / "base.txt").read_text(encoding="utf-8")
    dependency_names = {
        line.split(">=", 1)[0].strip()
        for line in base_requirements.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }

    assert "frontmatter" not in dependency_names
    assert "python-frontmatter" in dependency_names
