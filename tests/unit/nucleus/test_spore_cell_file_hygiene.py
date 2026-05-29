# ---
# domain: D-Genesis
# layer: test
# status: active
# ---
"""Tracked spore cell fixtures must stay lint-clean enough for CI."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SPORE_CELL_DIR = ROOT / "nucleus" / "Z-Spore" / "archetypes" / "cells"


def test_spore_python_cell_files_end_with_trailing_newline() -> None:
    offenders = [
        path.name
        for path in sorted(SPORE_CELL_DIR.glob("*.py"))
        if not path.read_text(encoding="utf-8").endswith("\n")
    ]

    assert offenders == [], (
        "Python archetype cell files must end with a trailing newline: " + ", ".join(offenders)
    )
