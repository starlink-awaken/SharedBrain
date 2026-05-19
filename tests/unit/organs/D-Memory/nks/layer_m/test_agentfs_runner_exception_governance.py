from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Agentfs Runner Exception Governance ≡ Test
# 内涵 ≝ {Test, Agentfs, Runner, Exception, Governance}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestAgentfsRunnerExceptionGovernance)}
# 功能 ⊢ {Test_Agentfs, Agentfs_Runner, Runner_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# ---

import os
import subprocess
import sys
from pathlib import Path

import pytest

from tests.unit.bootstrap import ensure_project_root_on_sys_path, load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[6]
MODULE_PATH = PROJECT_ROOT / "tests/unit/organs/D-Memory/nks/layer_m/test_agentfs.py"
ensure_project_root_on_sys_path(PROJECT_ROOT)


def _load_agentfs_test_module():
    return load_module_from_path("test_agentfs_runner_target", MODULE_PATH)


def _patch_agentfs_tests(monkeypatch: pytest.MonkeyPatch, module, replacement) -> None:
    monkeypatch.setattr(module.TestAgentFileSystem, "setup_class", classmethod(lambda cls: None))
    monkeypatch.setattr(module.TestAgentFileSystem, "teardown_class", classmethod(lambda cls: None))

    for name in dir(module.TestAgentFileSystem):
        if name.startswith("test_"):
            monkeypatch.setattr(module.TestAgentFileSystem, name, replacement)


def test_run_tests_returns_true_when_all_checks_succeed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_agentfs_test_module()
    _patch_agentfs_tests(monkeypatch, module, lambda self: None)

    assert module.run_tests() is True


def test_run_tests_returns_false_for_supported_assertion_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_agentfs_test_module()
    _patch_agentfs_tests(monkeypatch, module, lambda self: None)
    monkeypatch.setattr(
        module.TestAgentFileSystem,
        "test_01_initialization",
        lambda self: (_ for _ in ()).throw(AssertionError("agentfs boom")),
    )

    assert module.run_tests() is False


class ExternalAgentFSError(RuntimeError):
    """RuntimeError raised by an external runner dependency."""


def test_run_tests_propagates_external_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_agentfs_test_module()
    _patch_agentfs_tests(monkeypatch, module, lambda self: None)
    monkeypatch.setattr(
        module.TestAgentFileSystem,
        "test_01_initialization",
        lambda self: (_ for _ in ()).throw(ExternalAgentFSError("external boom")),
    )

    with pytest.raises(ExternalAgentFSError, match="external boom"):
        module.run_tests()


def test_standalone_runner_exits_zero() -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(PROJECT_ROOT)

    result = subprocess.run(
        [sys.executable, str(MODULE_PATH)],
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "AgentFileSystem Test Suite" in result.stdout
