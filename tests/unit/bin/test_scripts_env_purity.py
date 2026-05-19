from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit/bin
Summary: Guard scripts against import-time env mutation and IO side effects.
Authority: bin/AGENTS.md
---
"""

import ast
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _module_scope_has_call(path: Path, dotted_call: str) -> bool:
    module = ast.parse(path.read_text(encoding="utf-8"))
    needle = dotted_call.split(".")

    def _dotted_name(node: ast.AST) -> list[str] | None:
        if isinstance(node, ast.Name):
            return [node.id]
        if isinstance(node, ast.Attribute):
            parent = _dotted_name(node.value)
            if parent is None:
                return None
            return [*parent, node.attr]
        return None

    for node in module.body:
        value: ast.AST | None = None
        if isinstance(node, ast.Expr):
            value = node.value
        elif isinstance(node, ast.Assign):
            value = node.value
        elif isinstance(node, ast.AnnAssign):
            value = node.value
        if not isinstance(value, ast.Call):
            continue
        dotted = _dotted_name(value.func)
        if dotted is None:
            continue
        if dotted[-len(needle) :] == needle:
            return True
    return False


def test_fact_injection_scripts_avoid_import_time_db_io() -> None:
    targets = (
        PROJECT_ROOT / "scripts/inject_conflict.py",
        PROJECT_ROOT / "scripts/inject_longevity.py",
    )
    offenders: dict[str, list[str]] = {}
    for path in targets:
        hits: list[str] = []
        if _module_scope_has_call(path, "sqlite3.connect"):
            hits.append("sqlite3.connect")
        if _module_scope_has_call(path, "os.makedirs"):
            hits.append("os.makedirs")
        if hits:
            offenders[path.as_posix()] = hits

    assert offenders == {}, f"Import-time DB/FS side effects detected: {offenders}"


def test_collect_baseline_avoids_import_time_bootstrap_invocation() -> None:
    path = PROJECT_ROOT / "scripts/collect_baseline.py"
    assert not _module_scope_has_call(path, "ensure_project_root_on_sys_path")


def test_td021_batch_a_scripts_avoid_import_time_bootstrap_invocation() -> None:
    targets = (
        PROJECT_ROOT / "scripts/inject_conflicting_facts.py",
        PROJECT_ROOT / "scripts/inject_longevity_facts.py",
        PROJECT_ROOT / "scripts/verify_dlq_routing.py",
        PROJECT_ROOT / "scripts/verify_eu_preallocation.py",
    )

    offenders = [
        path.as_posix()
        for path in targets
        if _module_scope_has_call(path, "ensure_project_root_on_sys_path")
    ]

    assert offenders == [], f"Import-time bootstrap invocation detected: {offenders}"


def test_td024_batch_d_scripts_avoid_import_time_sys_path_mutation() -> None:
    targets = (
        PROJECT_ROOT / "scripts/update_coffee_consensus.py",
        PROJECT_ROOT / "scripts/verify_coffee_consensus.py",
        PROJECT_ROOT / "scripts/update_source_reputation.py",
        PROJECT_ROOT / "scripts/verify_knowledge_injection.py",
    )

    offenders = [
        path.as_posix()
        for path in targets
        if _module_scope_has_call(path, "sys.path.append")
    ]

    assert offenders == [], f"Import-time sys.path mutation detected: {offenders}"


def test_td024_batch_e_scripts_avoid_import_time_sys_path_mutation() -> None:
    targets = (
        PROJECT_ROOT / "scripts/test_phase4_stress.py",
        PROJECT_ROOT / "scripts/trigger_hitl_intervention.py",
        PROJECT_ROOT / "scripts/robustness_regression.py",
        PROJECT_ROOT / "scripts/hot_reload_telomere_scorer.py",
        PROJECT_ROOT / "scripts/execute_evolved_analysis.py",
        PROJECT_ROOT / "scripts/verify_resilience_final.py",
        PROJECT_ROOT / "scripts/simulate_registry_failure.py",
        PROJECT_ROOT / "scripts/simulate_brain_failure.py",
        PROJECT_ROOT / "scripts/dgenesis/test_bridge.py",
    )

    offenders = [
        path.as_posix()
        for path in targets
        if _module_scope_has_call(path, "sys.path.append")
        or _module_scope_has_call(path, "sys.path.insert")
    ]

    assert offenders == [], f"Import-time sys.path mutation detected: {offenders}"


def test_scripts_directory_avoids_module_scope_db_fs_and_sys_path_side_effects() -> None:
    banned_calls = (
        "sqlite3.connect",
        "os.makedirs",
        "sys.path.insert",
        "sys.path.append",
        "sys.path.extend",
        "sys.path.pop",
    )
    offenders: dict[str, list[str]] = {}
    for path in (PROJECT_ROOT / "scripts").rglob("*.py"):
        hits = [call for call in banned_calls if _module_scope_has_call(path, call)]
        if hits:
            offenders[path.as_posix()] = hits

    assert offenders == {}, f"Import-time side effects detected: {offenders}"
