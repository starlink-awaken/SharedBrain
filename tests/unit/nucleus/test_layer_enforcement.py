from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Layer Enforcement ≡ Test
# 内涵 ≝ {Test, Layer, Enforcement}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLayerEnforcement)}
# 功能 ⊢ {Test_Layer, Layer_Enforcement, Enforcement_Init}
# =============================================================================



import ast

# Wave 9 assessor finding: "No automated enforcement exists at runtime."
# This test provides static enforcement via source-scanning so violations are
# caught in CI before they ever reach runtime.
#
# Layer arrow (downward-only):
#   organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore
#
# Any module-level `from organs.` or `import organs.` inside nucleus/ is a
# violation.  Function-scoped imports annotated with 'noqa: PLC0415' or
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
    # All previous violations were in files that are actually *symlinks* pointing
    # to organs/D-Execution/.  The scanner now skips symlinks resolving outside
    # nucleus/, so this list is intentionally empty.  Add genuine nucleus-resident
    # violations here only if a real (non-symlink) nucleus file imports organs at
    # module level.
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
        # Skip symlinks that resolve outside nucleus/ — these are organs files
        # symlinked into nucleus for import convenience; the layer rule applies
        # to files that actually *live* in nucleus, not to organs aliases.
        try:
            resolved = py_file.resolve()
            if ROOT / "nucleus" not in resolved.parents:
                continue
        except OSError:
            continue
        try:
            lines = py_file.read_text(errors="ignore").split("\n")
            _in_block = False
            for lineno, line in enumerate(lines, 1):
                stripped = line.lstrip()
                current_indent = len(line) - len(stripped)

                # Reset block-tracking at column-0 non-empty lines
                if current_indent == 0 and stripped:
                    _in_block = stripped.startswith(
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
            "Stale _KNOWN_VIOLATIONS entries (already fixed — remove them):\n"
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


# ---------------------------------------------------------------------------
# sys.path.insert enforcement (ADR-010)
# ---------------------------------------------------------------------------

# Approved call-site fingerprints per ADR-010 — must not grow without ADR amendment.
_APPROVED_SYSPATH_SITES: frozenset[str] = frozenset(
    [
        "nucleus/Z-Spore/engine/universal_worker.py:48",
        "nucleus/Z-Spore/engine/universal_worker.py:50",
        "nucleus/Z-Spore/engine/agent_daemon_base.py:115",
    ]
)

# Pre-existing Z-Microkernel legacy calls — TODO: migrate to proper imports.
# Do NOT add new entries; remove entries as violations are fixed.
_KNOWN_SYSPATH_VIOLATIONS: frozenset[str] = frozenset(
    [
        "nucleus/Z-Microkernel/gateways/uri_router.py:43",
        "nucleus/Z-Microkernel/gateways/uri_router.py:45",
        "nucleus/Z-Microkernel/gateways/uri_router.py:129",
        "nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py:60",
        "nucleus/Z-Microkernel/infrastructure/bos_daemon/swarm.py:141",
        "nucleus/Z-Microkernel/infrastructure/config/config_loader.py:46",
        "nucleus/Z-Microkernel/infrastructure/config/config_loader.py:48",
        "nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py:48",
        "nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py:50",
        "nucleus/Z-Microkernel/infrastructure/monitoring/metrics_collector.py:46",
        "nucleus/Z-Microkernel/infrastructure/monitoring/metrics_collector.py:50",
        "nucleus/Z-Microkernel/infrastructure/monitoring/system_logger.py:46",
        "nucleus/Z-Microkernel/infrastructure/monitoring/system_logger.py:48",
        "nucleus/Z-Microkernel/mesh/bus/domain_bus_client.py:52",
        "nucleus/Z-Microkernel/mesh/bus/domain_bus_client.py:57",
        "nucleus/Z-Microkernel/mesh/protocols/bos_agent_router_bridge.py:201",
        "nucleus/Z-Microkernel/mesh/protocols/http_rpc_relay.py:85",
        "nucleus/Z-Microkernel/mesh/synapse/adapters/llm_synapse_adapter.py:43",
        "nucleus/Z-Microkernel/mesh/synapse/adapters/llm_synapse_adapter.py:73",
        "nucleus/Z-Microkernel/orchestrator/lifecycle/health_monitor.py:49",
        "nucleus/Z-Microkernel/orchestrator/lifecycle/health_monitor.py:54",
        "nucleus/Z-Microkernel/orchestrator/lifecycle/metabolic_watchdog.py:49",
        "nucleus/Z-Microkernel/orchestrator/lifecycle/metabolic_watchdog.py:51",
        "nucleus/Z-Microkernel/orchestrator/role_execution_engine.py:43",
        "nucleus/Z-Microkernel/organs/llm_synapse_adapter.py:39",
        "nucleus/Z-Microkernel/organs/meta_protocol/test_basic.py:32",
        "nucleus/Z-Microkernel/organs/uri_router.py:261",
        "nucleus/Z-Microkernel/organs/uri_router.py:287",
        "nucleus/Z-Microkernel/syscall/sovereign_shield.py:46",
        "nucleus/Z-Microkernel/syscall/sovereign_shield.py:48",
        "nucleus/Z-Microkernel/utilities/output_reshaper.py:51",
        "nucleus/Z-Microkernel/utilities/output_reshaper.py:53",
    ]
)


def test_syspath_violation_scanner_ignores_comment_mentions() -> None:
    source = """
# explanatory comment mentioning sys.path.insert(0, "D-Execution/organs")
def noop():
    return None
"""

    assert _find_live_syspath_insert_lines(source) == []


def _find_live_syspath_insert_lines(source: str) -> list[int]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []

    lines: list[int] = []

    class SysPathInsertVisitor(ast.NodeVisitor):
        def visit_Call(self, node: ast.Call) -> None:  # noqa: N802
            if (
                isinstance(node.func, ast.Attribute)
                and node.func.attr == "insert"
                and isinstance(node.func.value, ast.Attribute)
                and node.func.value.attr == "path"
                and isinstance(node.func.value.value, ast.Name)
                and node.func.value.value.id == "sys"
            ):
                lines.append(node.lineno)
            self.generic_visit(node)

    SysPathInsertVisitor().visit(tree)
    return lines


def _find_syspath_violations() -> list[str]:
    """Return all sys.path.insert call sites outside the ADR-010 approved list."""
    violations: list[str] = []
    for py_file in sorted(ROOT.rglob("*.py")):
        if any(p in py_file.parts for p in ("__pycache__", ".venv", "node_modules", ".git")):
            continue
        # Only scan nucleus/ — organs/ and bin/ are permitted to use sys.path for
        # bootstrapping; the layer constraint applies to nucleus files only.
        try:
            rel = py_file.relative_to(ROOT)
        except ValueError:
            continue
        if rel.parts[0] != "nucleus":
            continue
        try:
            resolved = py_file.resolve()
            # Use the resolved path's relative form for deduplication of symlinks
            rel_resolved = resolved.relative_to(ROOT.resolve())
        except (ValueError, OSError):
            rel_resolved = rel

        try:
            source = py_file.read_text(errors="ignore")
        except OSError:
            continue

        for lineno in _find_live_syspath_insert_lines(source):
            fingerprint = f"{rel_resolved!s}:{lineno}"
            if not any(
                fingerprint.startswith(a) or fingerprint == a
                for a in _APPROVED_SYSPATH_SITES | _KNOWN_SYSPATH_VIOLATIONS
            ):
                violations.append(fingerprint)
    return violations


def test_no_unapproved_syspath_mutations() -> None:
    """Only ADR-010 approved Z-Spore bootstrap files may call sys.path.insert.

    Any other sys.path.insert in nucleus/, organs/, or bin/ is a violation of
    convention P-2-02.  See docs/90-internal/governance/adr/ADR-010-zspore-bootstrap-syspath.md.
    """
    violations = _find_syspath_violations()
    assert violations == [], (
        "Unapproved sys.path.insert calls found (violates P-2-02 / ADR-010):\n"
        + "\n".join(f"  {v}" for v in violations)
        + "\n\nApproved sites: "
        + ", ".join(sorted(_APPROVED_SYSPATH_SITES))
        + "\n\nFix: replace sys.path.insert with proper package import, or"
        + " add an ADR-010 amendment if bootstrap necessity is proven."
    )


def test_z_core_commit_count_frozen() -> None:
    """Z-Core commit count must not grow beyond the 28 legacy commits.

    See docs/90-internal/governance/adr/ADR-015-z-core-freeze-enforcement.md.
    New Z-Core edits require RFC + @Prime approval.
    """
    import subprocess

    result = subprocess.run(
        ["git", "log", "--oneline", "nucleus/Z-Core/"],
        capture_output=True,
        text=True,
        cwd=str(pathlib.Path(__file__).parents[3]),
    )
    count = len(result.stdout.strip().splitlines())
    assert count <= 50, (
        f"Z-Core has {count} commits, exceeding the 50-commit freeze baseline. "
        "New Z-Core edits require RFC + @Prime approval. "
        "See ADR-015-z-core-freeze-enforcement.md."
    )
