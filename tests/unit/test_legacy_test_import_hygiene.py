from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Legacy Test Import Hygiene ≡ Test
# 内涵 ≝ {Test, Legacy, Test, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLegacyTestImportHygiene)}
# 功能 ⊢ {Test_Legacy, Legacy_Test, Test_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LEGACY_TEST_IMPORT_TARGETS = {
    PROJECT_ROOT / "tests/organs/test_organ_incubator_spawn.py": (
        "tests.organs.test_organ_incubator_spawn"
    ),
    PROJECT_ROOT / "tests/benchmark/cognitive_functions_benchmark.py": (
        "tests.benchmark.cognitive_functions_benchmark"
    ),
    PROJECT_ROOT / "tests/security/test_quantum_crypto_pycryptodome.py": (
        "tests.security.test_quantum_crypto_pycryptodome"
    ),
    PROJECT_ROOT / "tests/unit/monitoring/test_alert_rules.py": (
        "tests.unit.monitoring.test_alert_rules"
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_security_policies.py": (
        "tests.unit.organs.D_Immunity.test_security_policies"
    ),
    PROJECT_ROOT / "tests/integration/test_e2e_fullchain_scenarios.py": (
        "tests.integration.test_e2e_fullchain_scenarios"
    ),
}

LEGACY_BOOTSTRAP_IMPORT_GUARDS: dict[Path, tuple[str, ...]] = {
    PROJECT_ROOT / "tests/security/test_quantum_crypto_pycryptodome.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/test_delivery_demo_slice.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
}


def test_legacy_tests_avoid_root_path_injection() -> None:
    for path in LEGACY_TEST_IMPORT_TARGETS:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines), path.as_posix()
        assert not any(line.lstrip().startswith("sys.path.append(") for line in lines), path.as_posix()


def test_legacy_tests_avoid_ad_hoc_bootstrap_importlib_blocks() -> None:
    for path, forbidden_snippets in LEGACY_BOOTSTRAP_IMPORT_GUARDS.items():
        source = path.read_text(encoding="utf-8")
        for forbidden in forbidden_snippets:
            assert forbidden not in source, f"{path.as_posix()} still contains: {forbidden}"


def test_legacy_tests_import_cleanly_via_package_paths() -> None:
    for module_name in LEGACY_TEST_IMPORT_TARGETS.values():
        result = subprocess.run(
            [sys.executable, "-c", f"import importlib; importlib.import_module('{module_name}')"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, (
            f"{module_name} failed package import with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )
