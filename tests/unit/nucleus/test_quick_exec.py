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
# Test Quick Exec ≡ Test
# 内涵 ≝ {Test, Quick, Exec}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestQuickExec)}
# 功能 ⊢ {Test_Quick, Quick_Exec, Exec_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

from types import SimpleNamespace

from nucleus.Z_Microkernel.orchestrator.quick_exec import (
    ExecutionMode,
    LocalCapabilityRegistry,
    QuickExec,
)


def test_fs_read_returns_error_for_missing_file() -> None:
    registry = LocalCapabilityRegistry()

    result = registry._fs_read(path="does-not-exist.txt")

    assert result["status"] == "error"
    assert result["error"]


def test_code_search_returns_error_for_invalid_path_type() -> None:
    registry = LocalCapabilityRegistry()

    result = registry._code_search(pattern="TODO", path=object())

    assert result["status"] == "error"
    assert result["error"]


def test_execute_converts_handler_value_error_into_error_result() -> None:
    executor = QuickExec()
    executor._intent_classifier = SimpleNamespace(
        classify=lambda _intent: SimpleNamespace(
            level=SimpleNamespace(value="SIMPLE"),
            confidence=1.0,
        )
    )
    executor._parse_capability = lambda _intent, _params: "bos://fs/read"
    executor._registry.resolve = lambda _capability: (
        lambda **_params: (_ for _ in ()).throw(ValueError("boom"))
    )

    result = executor.execute("read file", {"path": "x"})

    assert result.status == "error"
    assert result.error == "boom"
    assert result.mode is ExecutionMode.HEADLESS
