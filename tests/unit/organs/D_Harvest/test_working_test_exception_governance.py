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
# Test Working Test Exception Governance ≡ Test
# 内涵 ≝ {Test, Working, Test, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestWorkingTestExceptionGovernance)}
# 功能 ⊢ {Test_Working, Working_Test, Test_Init}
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
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import pytest

from tests.unit.bootstrap import ensure_project_root_on_sys_path, load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
MODULE_PATH = PROJECT_ROOT / "organs/D_Harvest/tests/working_test.py"
ensure_project_root_on_sys_path(PROJECT_ROOT)


def _load_working_test_module():
    harvest_module = importlib.import_module("organs.D_Harvest")
    for name in (
        "HtmlContentExtractor",
        "QualityGate",
        "WebSourceConfig",
        "WebSourceConnector",
    ):
        if not hasattr(harvest_module, name):
            setattr(harvest_module, name, object())

    return load_module_from_path("wave44_working_test", MODULE_PATH)


class ExternalWorkingTestError(RuntimeError):
    """RuntimeError raised by an external dependency in the working test."""


def _patch_harvest_dependencies(
    monkeypatch: pytest.MonkeyPatch,
    module,
    *,
    fetch_error: BaseException | None = None,
    extract_error: BaseException | None = None,
    validate_error: BaseException | None = None,
) -> None:
    raw = types.SimpleNamespace(
        metadata={"content_length": 128, "status_code": 200},
        content_type="text/html",
    )
    knowledge = types.SimpleNamespace(
        title="Example",
        body="harvest body",
        uri="bos://harvest/example",
    )
    validated = [
        types.SimpleNamespace(
            quality_score=0.95,
            validation_reasons=["looks-good"],
        )
    ]

    class FakeWebSourceConnector:
        def __init__(self, _config) -> None:
            pass

        async def fetch(self):
            if fetch_error is not None:
                raise fetch_error
            return raw

    class FakeHtmlContentExtractor:
        async def extract(self, _raw):
            if extract_error is not None:
                raise extract_error
            return knowledge

    class FakeQualityGate:
        async def validate(self, _items):
            if validate_error is not None:
                raise validate_error
            return validated

    monkeypatch.setattr(
        module,
        "WebSourceConfig",
        lambda **kwargs: types.SimpleNamespace(**kwargs),
    )
    monkeypatch.setattr(module, "WebSourceConnector", FakeWebSourceConnector)
    monkeypatch.setattr(module, "HtmlContentExtractor", FakeHtmlContentExtractor)
    monkeypatch.setattr(module, "QualityGate", FakeQualityGate)


def test_harvest_cycle_returns_false_on_supported_fetch_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_working_test_module()
    _patch_harvest_dependencies(monkeypatch, module, fetch_error=RuntimeError("fetch boom"))

    stdout = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(io.StringIO()):
        result = asyncio.run(module.test_harvest_cycle())

    assert result is False
    assert "❌ Fetch failed: fetch boom" in stdout.getvalue()


def test_harvest_cycle_propagates_external_fetch_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_working_test_module()
    _patch_harvest_dependencies(
        monkeypatch,
        module,
        fetch_error=ExternalWorkingTestError("external fetch failed"),
    )

    with pytest.raises(ExternalWorkingTestError, match="external fetch failed"):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            asyncio.run(module.test_harvest_cycle())


def test_harvest_cycle_propagates_external_extraction_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_working_test_module()
    _patch_harvest_dependencies(
        monkeypatch,
        module,
        extract_error=ExternalWorkingTestError("external extraction failed"),
    )

    with pytest.raises(ExternalWorkingTestError, match="external extraction failed"):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            asyncio.run(module.test_harvest_cycle())


def test_harvest_cycle_propagates_external_quality_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _load_working_test_module()
    _patch_harvest_dependencies(
        monkeypatch,
        module,
        validate_error=ExternalWorkingTestError("external quality failed"),
    )

    with pytest.raises(ExternalWorkingTestError, match="external quality failed"):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            asyncio.run(module.test_harvest_cycle())


def test_main_returns_one_on_supported_cycle_error(monkeypatch: pytest.MonkeyPatch) -> None:
    module = _load_working_test_module()

    async def fake_cycle() -> bool:
        raise RuntimeError("cycle failed")

    monkeypatch.setattr(module, "test_harvest_cycle", fake_cycle)

    stdout = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(io.StringIO()):
        exit_code = asyncio.run(module.main())

    assert exit_code == 1
    assert "❌ Test execution failed: cycle failed" in stdout.getvalue()


def test_main_propagates_external_cycle_error(monkeypatch: pytest.MonkeyPatch) -> None:
    module = _load_working_test_module()

    async def fake_cycle() -> bool:
        raise ExternalWorkingTestError("external cycle failed")

    monkeypatch.setattr(module, "test_harvest_cycle", fake_cycle)

    with pytest.raises(ExternalWorkingTestError, match="external cycle failed"):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            asyncio.run(module.main())
