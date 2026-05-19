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
# Test Committee Flow Demo ≡ Test
# 内涵 ≝ {Test, Committee, Flow, Demo}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCommitteeFlowDemo)}
# 功能 ⊢ {Test_Committee, Committee_Flow, Flow_Init}
# =============================================================================

# ---
# domain: global
# layer: test
# status: active
# ---

import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest
import requests

from demos.examples.demos import committee_flow_demo as demo


class UnsupportedError(RuntimeError):
    """Custom exception that demo boundaries must not swallow."""


class _Response:
    def __init__(
        self,
        *,
        json_data: object | None = None,
        json_error: Exception | None = None,
        status_error: Exception | None = None,
    ) -> None:
        self._json_data = json_data
        self._json_error = json_error
        self._status_error = status_error

    def json(self) -> object:
        if self._json_error is not None:
            raise self._json_error
        return self._json_data

    def raise_for_status(self) -> None:
        if self._status_error is not None:
            raise self._status_error


def _write_committee_module(project_root) -> None:
    committee_path = project_root / "organs" / "D_Governance" / "organs" / "committee.py"
    committee_path.parent.mkdir(parents=True)
    committee_path.write_text("class Committee: ...\n", encoding="utf-8")


class TestCheckDaemon:
    def test_returns_false_on_request_failure(self) -> None:
        with patch.object(demo.requests, "get", side_effect=requests.Timeout("unreachable")):
            assert demo._check_daemon() is False

    def test_returns_false_on_parse_failure(self) -> None:
        response = _Response(json_error=json.JSONDecodeError("bad json", "{}", 0))

        with patch.object(demo.requests, "get", return_value=response):
            assert demo._check_daemon() is False

    def test_does_not_swallow_unsupported_exception(self) -> None:
        with patch.object(demo.requests, "get", side_effect=UnsupportedError("boom")):
            with pytest.raises(UnsupportedError, match="boom"):
                demo._check_daemon()


class TestTryGovernanceDirect:
    def test_reports_supported_loader_failure(self, tmp_path) -> None:
        _write_committee_module(tmp_path)

        class _Loader:
            def exec_module(self, module) -> None:
                raise ModuleNotFoundError("optional dependency missing")

        spec = SimpleNamespace(loader=_Loader())

        with (
            patch.object(demo, "PROJECT_ROOT", tmp_path),
            patch("importlib.util.spec_from_file_location", return_value=spec),
            patch("importlib.util.module_from_spec", return_value=object()),
        ):
            result = demo._try_governance_direct()

        assert result["method"] == "none"
        assert result["import_error"] == "optional dependency missing"

    def test_reports_supported_instantiation_failure(self, tmp_path) -> None:
        _write_committee_module(tmp_path)

        class _Loader:
            def exec_module(self, module) -> None:
                return None

        class _BrokenCommittee:
            def __init__(self) -> None:
                raise TypeError("constructor mismatch")

        spec = SimpleNamespace(loader=_Loader())
        module = SimpleNamespace(Committee=_BrokenCommittee)

        with (
            patch.object(demo, "PROJECT_ROOT", tmp_path),
            patch("importlib.util.spec_from_file_location", return_value=spec),
            patch("importlib.util.module_from_spec", return_value=module),
        ):
            result = demo._try_governance_direct()

        assert result["module_loaded"] is True
        assert result["class_found"] == "Committee"
        assert result["instantiation_error"] == "constructor mismatch"

    def test_does_not_swallow_unsupported_loader_exception(self, tmp_path) -> None:
        _write_committee_module(tmp_path)

        class _Loader:
            def exec_module(self, module) -> None:
                raise UnsupportedError("boom")

        spec = SimpleNamespace(loader=_Loader())

        with (
            patch.object(demo, "PROJECT_ROOT", tmp_path),
            patch("importlib.util.spec_from_file_location", return_value=spec),
            patch("importlib.util.module_from_spec", return_value=object()),
        ):
            with pytest.raises(UnsupportedError, match="boom"):
                demo._try_governance_direct()

    def test_does_not_swallow_unsupported_instantiation_exception(self, tmp_path) -> None:
        _write_committee_module(tmp_path)

        class _Loader:
            def exec_module(self, module) -> None:
                return None

        class _BrokenCommittee:
            def __init__(self) -> None:
                raise UnsupportedError("boom")

        spec = SimpleNamespace(loader=_Loader())
        module = SimpleNamespace(Committee=_BrokenCommittee)

        with (
            patch.object(demo, "PROJECT_ROOT", tmp_path),
            patch("importlib.util.spec_from_file_location", return_value=spec),
            patch("importlib.util.module_from_spec", return_value=module),
        ):
            with pytest.raises(UnsupportedError, match="boom"):
                demo._try_governance_direct()


class TestMain:
    def test_falls_back_to_direct_governance_on_api_request_failure(
        self,
        capsys: pytest.CaptureFixture[str],
        tmp_path,
    ) -> None:
        fallback_result = {
            "method": "direct_import",
            "module_loaded": True,
            "class_found": "Committee",
            "proposal_created": "proposal-1",
            "deliberation_added": True,
        }

        with (
            patch.object(demo, "PROJECT_ROOT", tmp_path),
            patch.object(demo, "_check_daemon", return_value=True),
            patch.object(demo, "_post", side_effect=requests.Timeout("api offline")),
            patch.object(
                demo, "_try_governance_direct", return_value=fallback_result
            ) as direct_mock,
            patch.object(demo, "_show_cli_workflow", return_value=None),
        ):
            assert demo.main() == 0

        direct_mock.assert_called_once_with()
        output = capsys.readouterr().out
        assert "Governance API endpoint not yet live in daemon" in output
        assert "Falling back to direct D-Governance organ call" in output
        assert "committee.py loaded" in output

    def test_does_not_swallow_unexpected_post_exception(self) -> None:
        with (
            patch.object(demo, "_check_daemon", return_value=True),
            patch.object(demo, "_post", side_effect=UnsupportedError("boom")),
        ):
            with pytest.raises(UnsupportedError, match="boom"):
                demo.main()
