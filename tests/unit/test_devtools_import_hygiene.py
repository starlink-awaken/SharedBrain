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
# Test Devtools Import Hygiene ≡ Test
# 内涵 ≝ {Test, Devtools, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDevtoolsImportHygiene)}
# 功能 ⊢ {Test_Devtools, Devtools_Import, Import_Init}
# =============================================================================



import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_VALIDATION_SCRIPT = (
    PROJECT_ROOT / "tests" / "tools" / "devtools" / "test_config_validation.py"
)
RULE_VALIDATOR_SCRIPT = PROJECT_ROOT / "tests" / "tools" / "devtools" / "test_rule_validator.py"


def test_devtools_test_scripts_use_local_bootstrap_and_canonical_rule_imports() -> None:
    expected = {
        CONFIG_VALIDATION_SCRIPT: (
            "from tests.tools.devtools.bootstrap import ensure_project_root_on_sys_path",
            "from bin.devtools.rules.rule_models import (",
        ),
        RULE_VALIDATOR_SCRIPT: (
            "from tests.tools.devtools.bootstrap import ensure_project_root_on_sys_path",
            "from bin.devtools.rules.rule_validator import (",
        ),
    }
    forbidden = (
        "sys.path.insert",
        "sys.path.append",
        "from rule_models import",
        "from rule_validator import",
    )

    for script, snippets in expected.items():
        source = script.read_text(encoding="utf-8")
        for needle in forbidden:
            assert needle not in source, (
                f"{script.name} regressed to legacy devtools import hack: {needle}"
            )
        for snippet in snippets:
            assert snippet in source, (
                f"{script.name} missing expected import hygiene snippet: {snippet}"
            )


def test_devtools_test_scripts_import_cleanly_via_package_paths() -> None:
    package_imports = (
        "tests.tools.devtools.test_config_validation",
        "tests.tools.devtools.test_rule_validator",
    )

    for module_name in package_imports:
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
