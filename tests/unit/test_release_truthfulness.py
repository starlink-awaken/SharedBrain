from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Guardrails for canonical release truth across public overview documents.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Release Truthfulness ≡ Test
# 内涵 ≝ {Test, Release, Truthfulness}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestReleaseTruthfulness)}
# 功能 ⊢ {Test_Release, Release_Truthfulness, Truthfulness_Init}
# =============================================================================



import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
README_PATH = PROJECT_ROOT / "README.md"
PRODUCT_ARCH_PATH = PROJECT_ROOT / "docs/archive/root_cleanup_20260428/PRODUCT_ARCHITECTURE.md"
FEATURES_OVERVIEW_PATH = PROJECT_ROOT / "docs/archive/root_cleanup_20260428/FEATURES_OVERVIEW.md"
VERSION_JSON_PATH = PROJECT_ROOT / "version.json"

VERSION_RE = re.compile(r"\bv?(\d+\.\d+\.\d+)\b")
MILESTONE_RE = re.compile(r"\bM\d+\b")
HISTORICAL_MARKERS = ("historical", "legacy", "roadmap", "milestone snapshot", "历史")


def _canonical_version() -> str:
    payload = json.loads(VERSION_JSON_PATH.read_text(encoding="utf-8"))
    return str(payload["version"])


def _header_text(path: Path, lines: int = 12) -> str:
    return "\n".join(path.read_text(encoding="utf-8").splitlines()[:lines])


def test_public_overview_docs_expose_canonical_release_in_header() -> None:
    canonical_version = _canonical_version()
    canonical_token = f"v{canonical_version}"

    readme_header = _header_text(README_PATH)
    product_arch_header = _header_text(PRODUCT_ARCH_PATH)

    assert canonical_version in readme_header or canonical_token in readme_header
    assert canonical_version in product_arch_header or canonical_token in product_arch_header


def test_non_canonical_milestones_in_public_overviews_are_explicitly_historical() -> None:
    canonical_version = _canonical_version()
    offenders: list[str] = []

    for path in (README_PATH, FEATURES_OVERVIEW_PATH):
        if any(marker in _header_text(path).lower() for marker in HISTORICAL_MARKERS):
            continue
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            lower_line = line.lower()
            numeric_versions = [token for token in VERSION_RE.findall(line) if token != canonical_version]
            milestone_tokens = MILESTONE_RE.findall(line)
            if not numeric_versions and not milestone_tokens:
                continue
            if any(marker in lower_line for marker in HISTORICAL_MARKERS):
                continue
            offenders.append(f"{path.relative_to(PROJECT_ROOT)}:{line_number}: {line.strip()}")

    assert not offenders, (
        "Non-canonical versions and milestone labels in public overviews must be explicitly marked as historical:\n"
        + "\n".join(offenders)
    )
