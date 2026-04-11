"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Regression guard for shared import bootstrap usage across legacy tests.
Authority: bin/AGENTS.md
---
"""

from __future__ import annotations

from pathlib import Path

from bin.check_import_topology import check_file, scan_project

PROJECT_ROOT = Path(__file__).resolve().parents[3]
KNOWN_LEGACY_MODULE_SCOPE_MUTATORS = [
    "tests/integration/test_cross_dimension_integration.py",
    "tests/stress/test_omega_hive_optimization.py",
    "tests/stress/test_omega_hive_stress.py",
    "tests/unit/cloud/test_billing.py",
    "tests/unit/cloud/test_gateway.py",
    "tests/unit/organs/D-Execution/engine/test_knowledge_feedback_loop.py",
    "tests/unit/organs/D-Execution/engine/test_predictive_load_balancer.py",
    "tests/unit/organs/D-Execution/engine/test_session_context_store.py",
    "tests/unit/organs/D-Execution/engine/test_slo_scheduler.py",
    "tests/unit/organs/D-Execution/engine/test_task_dependency_dag.py",
    "tests/unit/organs/D-Gateway/growth/test_dashboard_api.py",
    "tests/unit/test_extension_framework.py",
    "tests/unit/nucleus/Z-Microkernel/conftest.py",
]


def test_known_legacy_tests_use_shared_bootstrap_helpers() -> None:
    for relative_path in KNOWN_LEGACY_MODULE_SCOPE_MUTATORS:
        assert check_file(PROJECT_ROOT / relative_path) == [], relative_path


def test_import_topology_scan_reports_clean_repo() -> None:
    assert scan_project() == []
