from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Compliance Dashboard Exception Governance ≡ Test
# 内涵 ≝ {Test, Compliance, Dashboard, Exception, Governance}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, TestComplianceDashboardExceptionGovernance)}
# 功能 ⊢ {Test_Compliance, Compliance_Dashboard, Dashboard_Init}
# =============================================================================

# ---
# Type: Test
# Status: ACTIVE
# Layer: L4
# Domain: bin
# ---

import importlib.util
import json
import sys
import types
from pathlib import Path
from types import SimpleNamespace

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[4]
MODULE_PATH = PROJECT_ROOT / "bin/devtools/governance/compliance_dashboard.py"


def _load_compliance_dashboard_module():
    fake_flask = types.ModuleType("flask")

    class FakeJSONPayload:
        def __init__(self, payload):
            self.payload = payload

        def get_json(self):
            return self.payload

        def get_data(self, as_text: bool = False):
            data = json.dumps(self.payload)
            return data if as_text else data.encode()

    class FakeResponse:
        def __init__(self, payload, status_code: int = 200):
            if isinstance(payload, FakeJSONPayload):
                payload = payload.payload
            self._payload = payload
            self.status_code = status_code

        def get_json(self):
            return self._payload

    class FakeFlask:
        def __init__(self, _name: str):
            self.config = {}
            self._routes: dict[str, object] = {}

        def route(self, path: str):
            def decorator(func):
                self._routes[path] = func
                return func

            return decorator

        def test_client(self):
            app = self

            class FakeTestClient:
                def get(self, path: str):
                    result = app._routes[path]()
                    if isinstance(result, tuple):
                        payload, status_code = result
                        return FakeResponse(payload, status_code)
                    return FakeResponse(result)

            return FakeTestClient()

    fake_flask.Flask = FakeFlask
    fake_flask.jsonify = lambda payload: FakeJSONPayload(payload)
    fake_flask.render_template_string = lambda template: template
    sys.modules["flask"] = fake_flask

    fake_immunity_organs = types.ModuleType("organs.D_Immunity.organs")
    fake_immunity_organs.__path__ = []
    sys.modules["organs.D_Immunity.organs"] = fake_immunity_organs

    fake_audit_ledger = types.ModuleType("organs.D_Immunity.organs.audit_ledger")
    fake_audit_ledger.AuditLedger = object
    sys.modules["organs.D_Immunity.organs.audit_ledger"] = fake_audit_ledger

    fake_immunity_static = types.ModuleType("organs.D_Immunity.organs.static")
    fake_immunity_static.ArchitectureValidator = object
    fake_immunity_static.ComplianceMonitor = object
    sys.modules["organs.D_Immunity.organs.static"] = fake_immunity_static

    spec = importlib.util.spec_from_file_location("wave46_compliance_dashboard", MODULE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ExternalComplianceDashboardError(RuntimeError):
    """RuntimeError raised by an external dashboard dependency."""


def _make_client(module, *, validate_all):
    module.validator = SimpleNamespace(validate_all=validate_all)
    module.app.config.update(TESTING=True, PROPAGATE_EXCEPTIONS=True)
    return module.app.test_client()


def test_metrics_route_returns_500_on_supported_runtime_error() -> None:
    module = _load_compliance_dashboard_module()

    def validate_all():
        raise RuntimeError("metrics boom")

    client = _make_client(module, validate_all=validate_all)
    response = client.get("/api/metrics")

    assert response.status_code == 500
    assert response.get_json() == {"error": "metrics boom"}


def test_metrics_route_propagates_external_runtime_error() -> None:
    module = _load_compliance_dashboard_module()

    def validate_all():
        raise ExternalComplianceDashboardError("metrics exploded")

    client = _make_client(module, validate_all=validate_all)

    with pytest.raises(ExternalComplianceDashboardError, match="metrics exploded"):
        client.get("/api/metrics")


def test_violations_route_propagates_external_runtime_error() -> None:
    module = _load_compliance_dashboard_module()

    def validate_all():
        raise ExternalComplianceDashboardError("violations exploded")

    client = _make_client(module, validate_all=validate_all)

    with pytest.raises(ExternalComplianceDashboardError, match="violations exploded"):
        client.get("/api/violations")


def test_scan_route_propagates_external_runtime_error() -> None:
    module = _load_compliance_dashboard_module()

    def validate_all():
        raise ExternalComplianceDashboardError("scan exploded")

    client = _make_client(module, validate_all=validate_all)

    with pytest.raises(ExternalComplianceDashboardError, match="scan exploded"):
        client.get("/api/scan")
