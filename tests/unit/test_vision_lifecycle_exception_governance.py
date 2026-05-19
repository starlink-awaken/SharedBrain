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
# Test Vision Lifecycle Exception Governance ≡ Test
# 内涵 ≝ {Test, Vision, Lifecycle, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVisionLifecycleExceptionGovernance)}
# 功能 ⊢ {Test_Vision, Vision_Lifecycle, Lifecycle_Init}
# =============================================================================

# ---
# domain: tests
# layer: unit
# status: active
# ---

import asyncio
import importlib
import io
import types
from contextlib import redirect_stdout
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODULE_PATH = PROJECT_ROOT / "tests/integration/test_vision_lifecycle.py"


def _load_vision_lifecycle_module():
    module = importlib.import_module("tests.integration.test_vision_lifecycle")
    return importlib.reload(module)


class ExternalVisionLifecycleError(RuntimeError):
    """RuntimeError raised by an external route dependency."""


def test_audit_vision_lifecycle_continues_on_supported_runtime_error(monkeypatch) -> None:
    module = _load_vision_lifecycle_module()

    async def fake_call(uri: str, _params: dict):
        if uri == "bos://execution/vision/submit":
            raise RuntimeError("router boom")
        if uri == "bos://economy/ledger/balance":
            return {"balance": 42}
        if uri == "bos://memory/fact/query":
            return {"results": [1, 2, 3]}
        return {"results": []}

    monkeypatch.setattr(module, "Router", types.SimpleNamespace(call=fake_call))

    stdout = io.StringIO()
    with redirect_stdout(stdout):
        asyncio.run(module.audit_vision_lifecycle())

    output = stdout.getvalue()
    assert "❌ Router Audit Failed: router boom" in output
    assert "Economy Balance: {'balance': 42}" in output
    assert "FactGraph Count: 3" in output
    assert "P2P Query Result: {'results': []}" in output


def test_audit_vision_lifecycle_propagates_external_runtime_error(monkeypatch) -> None:
    module = _load_vision_lifecycle_module()

    async def fake_call(uri: str, _params: dict):
        if uri == "bos://memory/fact/query":
            raise ExternalVisionLifecycleError("memory route exploded")
        if uri == "bos://execution/vision/submit":
            return {"status": "success"}
        if uri == "bos://economy/ledger/balance":
            return {"balance": 42}
        return {"results": []}

    monkeypatch.setattr(module, "Router", types.SimpleNamespace(call=fake_call))

    with redirect_stdout(io.StringIO()):
        try:
            asyncio.run(module.audit_vision_lifecycle())
        except ExternalVisionLifecycleError as exc:
            assert str(exc) == "memory route exploded"
        else:
            raise AssertionError("ExternalVisionLifecycleError should propagate")


def test_audit_vision_lifecycle_continues_on_supported_cancelled_error(monkeypatch) -> None:
    module = _load_vision_lifecycle_module()

    async def fake_call(uri: str, _params: dict):
        if uri == "bos://economy/ledger/balance":
            raise asyncio.CancelledError("route cancelled")
        if uri == "bos://execution/vision/submit":
            return {"status": "success"}
        if uri == "bos://memory/fact/query":
            return {"results": [1]}
        return {"results": []}

    monkeypatch.setattr(module, "Router", types.SimpleNamespace(call=fake_call))

    stdout = io.StringIO()
    with redirect_stdout(stdout):
        asyncio.run(module.audit_vision_lifecycle())

    output = stdout.getvalue()
    assert "❌ Economy Audit Failed: route cancelled" in output
    assert "FactGraph Count: 1" in output
    assert "P2P Query Result: {'results': []}" in output
