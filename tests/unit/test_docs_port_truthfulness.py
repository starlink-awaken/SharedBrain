from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for canonical documentation port consistency.
Authority: docs/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Docs Port Truthfulness ≡ Test
# 内涵 ≝ {Test, Docs, Port, Truthfulness}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDocsPortTruthfulness)}
# 功能 ⊢ {Test_Docs, Docs_Port, Port_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DOCS_ROOT = PROJECT_ROOT / "docs"

# These files intentionally track historical inconsistency and may mention the
# retired port while documenting cleanup work.
ALLOWED_LEGACY_PORT_FILES = {
    Path("docs/25-implementation/active/20260311-stability-governance-program/README.md"),
    Path("docs/90-internal/reports/general/progress.md"),
    Path("docs/99-internal/02-plans/2026-03-23-technical-debt-roadmap.md"),
}
NON_CANONICAL_WORK_ARTIFACT_PARTS = ("docs", "90-internal", "root-memory", "WORK")


def _iter_canonical_docs() -> list[Path]:
    files: list[Path] = []
    for path in DOCS_ROOT.rglob("*.md"):
        relative_path = path.relative_to(PROJECT_ROOT)
        if "archive" in relative_path.parts:
            continue
        if relative_path.parts[:2] == ("docs", "plans"):
            continue
        if relative_path.parts[:4] == NON_CANONICAL_WORK_ARTIFACT_PARTS:
            continue
        if relative_path in ALLOWED_LEGACY_PORT_FILES:
            continue
        files.append(path)
    return sorted(files)


def test_canonical_docs_do_not_reference_retired_mcp_port() -> None:
    offenders: list[str] = []

    for path in _iter_canonical_docs():
        relative_path = path.relative_to(PROJECT_ROOT)
        content = path.read_text(encoding="utf-8")
        if "7433" not in content:
            continue

        for line_number, line in enumerate(content.splitlines(), start=1):
            if "7433" in line:
                offenders.append(f"{relative_path}:{line_number}: {line.strip()}")

    assert not offenders, "Retired MCP port 7433 still appears in canonical docs:\n" + "\n".join(
        offenders
    )
