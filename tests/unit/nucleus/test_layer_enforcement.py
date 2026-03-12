"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
domain: nucleus
layer: test
Summary: 'Enforce B-OS layer dependency rule: nucleus must not import organs at module level.'
---
"""
from __future__ import annotations

# Wave 9 assessor finding: "No automated enforcement exists at runtime."
# This test provides static enforcement via source-scanning so violations are
# caught in CI before they ever reach runtime.
#
# Layer arrow (downward-only):
#   organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore
#
# Any module-level `from organs.` or `import organs.` inside nucleus/ is a
# violation.  Function-scoped imports annotated with `# noqa: PLC0415` or
# guarded by `TYPE_CHECKING` are explicitly allowed.

import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).parents[3]

# ---------------------------------------------------------------------------
# Known pre-existing violations — documented as architectural debt.
# Add entries here ONLY for legacy violations that predate this enforcement.
# Each entry is a prefix-match on "<rel_path>:<lineno>: <import_stmt>".
# TODO: resolve these violations and remove them from the allowlist.
# ---------------------------------------------------------------------------
_KNOWN_VIOLATIONS: list[str] = [
    # --- Pre-existing debt (Wave 9 baseline) — TODO: fix and remove ---
    # nucleus/Z-Microkernel layer violations
    "nucleus/Z-Microkernel/gateways/cognitive_gateway.py:14: from organs.D_Execution",
    "nucleus/Z-Microkernel/organs/refinement_daemon.py:23: from organs.D_Execution",
    # nucleus/Z-Spore layer violations
    "nucleus/Z-Spore/engine/capability_registry.py:40: from organs.D_Execution",
    "nucleus/Z-Spore/engine/cognitive_bus.py:15: from organs.D_Execution",
    "nucleus/Z-Spore/engine/cognitive_gateway.py:14: from organs.D_Execution",
    "nucleus/Z-Spore/engine/copilot_worker.py:6: from organs.D_Execution",
    "nucleus/Z-Spore/engine/gemini_worker.py:6: from organs.D_Execution",
    "nucleus/Z-Spore/engine/kiro_adapter.py:6: from organs.D_Execution",
    "nucleus/Z-Spore/engine/opencode_worker.py:7: from organs.D_Execution",
    "nucleus/Z-Spore/engine/refinement_daemon.py:23: from organs.D_Execution",
    "nucleus/Z-Spore/engine/task_manager.py:16: from organs.D_Execution",
]


def _find_nucleus_layer_violations() -> list[str]:
    """Scan nucleus source files for module-level organ imports."""
    violations: list[str] = []
    nucleus_dir = ROOT / "nucleus"
    if not nucleus_dir.exists():
        return violations

    for py_file in sorted(nucleus_dir.rglob("*.py")):
        if "__pycache__" in py_file.parts:
            continue
        try:
            lines = py_file.read_text(errors="ignore").split("\n")
            in_block = False
            for lineno, line in enumerate(lines, 1):
                stripped = line.lstrip()
                current_indent = len(line) - len(stripped)

                # Reset block-tracking at column-0 non-empty lines
                if current_indent == 0 and stripped:
                    in_block = stripped.startswith(
                        ("def ", "async def ", "class ", "try:", "if ", "with ", "for ", "while ")
                    )

                # Only flag top-level (indent == 0) organ imports
                if current_indent == 0 and re.match(r"^from organs\.|^import organs\.", stripped):
                    if "# noqa" not in line and "TYPE_CHECKING" not in stripped:
                        rel = py_file.relative_to(ROOT)
                        violations.append(f"{rel}:{lineno}: {stripped[:80]}")
        except Exception:  # noqa: BLE001
            pass

    return violations


def _is_known(violation: str) -> bool:
    return any(violation.startswith(k) for k in _KNOWN_VIOLATIONS)


def test_no_nucleus_module_level_organ_imports() -> None:
    """Nucleus must not import from organs at module level (layer arrow enforcement).

    New violations will FAIL this test.  Pre-existing debt is tracked in
    ``_KNOWN_VIOLATIONS`` above and marked xfail until resolved.
    """
    all_violations = _find_nucleus_layer_violations()
    new_violations = [v for v in all_violations if not _is_known(v)]
    known_present = [v for v in all_violations if _is_known(v)]

    # Warn about known debt that has already been resolved (stale allowlist entry)
    stale = [k for k in _KNOWN_VIOLATIONS if not any(v.startswith(k) for v in all_violations)]
    if stale:
        import warnings

        warnings.warn(
            f"Stale _KNOWN_VIOLATIONS entries (already fixed — remove them):\n"
            + "\n".join(f"  {s}" for s in stale),
            stacklevel=1,
        )

    assert new_violations == [], (
        "Layer violations found — nucleus importing organs at module level:\n"
        + "\n".join(f"  {v}" for v in new_violations)
        + "\n\nFix by moving the import inside a function, adding `# noqa: PLC0415`,\n"
        + "or guarding with `if TYPE_CHECKING:`.  If this is pre-existing debt,\n"
        + "add the entry to `_KNOWN_VIOLATIONS` in this file with a TODO comment."
    )

    if known_present:
        pytest.xfail(
            f"Pre-existing layer debt still present ({len(known_present)} violations):\n"
            + "\n".join(f"  {v}" for v in known_present)
        )
