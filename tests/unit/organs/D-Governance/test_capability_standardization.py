# ---
# domain: D-Governance
# layer: test
# status: active
# ---
"""Tests for CapabilityStandardization — interface compliance enforcement."""
from __future__ import annotations

import importlib.util
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location("tests_unit_organs_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

try:
    from organs.D_Governance.organs.capability_standardization import (
        CapabilityStandard,
        CapabilityStandardization,
        ComplianceResult,
    )

    _HAS_MODULE = True
except ImportError:
    _HAS_MODULE = False

pytestmark = pytest.mark.skipif(
    not _HAS_MODULE, reason="capability_standardization not importable"
)


@pytest.fixture
def cs() -> CapabilityStandardization:
    return CapabilityStandardization()


@pytest.fixture
def mcp_standard() -> CapabilityStandard:
    return CapabilityStandard(
        standard_id="mcp-v1",
        name="MCP v1",
        description="Minimum MCP compliance",
        required_interfaces=["tool_call", "list_tools"],
    )


class TestDefineStandard:
    def test_define_and_get(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        got = cs.get_standard("mcp-v1")
        assert got is not None
        assert got.name == "MCP v1"

    def test_list_standards(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        assert len(cs.list_standards()) == 1

    def test_unknown_standard_returns_none(self, cs: CapabilityStandardization) -> None:
        assert cs.get_standard("nope") is None


class TestCheckCompliance:
    def test_fully_compliant(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        result = cs.check_compliance("agent-1", ["tool_call", "list_tools", "extra"], "mcp-v1")
        assert result.compliant is True
        assert result.missing == []
        assert result.extra == ["extra"]

    def test_non_compliant_missing(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        result = cs.check_compliance("agent-1", ["tool_call"], "mcp-v1")
        assert result.compliant is False
        assert "list_tools" in result.missing

    def test_unknown_standard_raises(self, cs: CapabilityStandardization) -> None:
        with pytest.raises(KeyError):
            cs.check_compliance("agent-1", [], "unknown")

    def test_result_is_dataclass(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        result = cs.check_compliance("agent-1", ["tool_call", "list_tools"], "mcp-v1")
        assert isinstance(result, ComplianceResult)


class TestCompliantEntities:
    def test_get_compliant(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        cs.check_compliance("a1", ["tool_call", "list_tools"], "mcp-v1")
        cs.check_compliance("a2", ["tool_call"], "mcp-v1")
        assert cs.get_compliant_entities("mcp-v1") == ["a1"]

    def test_get_non_compliant(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        cs.check_compliance("a1", ["tool_call", "list_tools"], "mcp-v1")
        cs.check_compliance("a2", ["tool_call"], "mcp-v1")
        assert cs.get_non_compliant_entities("mcp-v1") == ["a2"]


class TestComplianceMatrix:
    def test_matrix_structure(self, cs: CapabilityStandardization) -> None:
        s1 = CapabilityStandard("s1", "S1", "desc", ["a"])
        s2 = CapabilityStandard("s2", "S2", "desc", ["a", "b"])
        cs.define_standard(s1)
        cs.define_standard(s2)
        cs.check_compliance("e1", ["a"], "s1")
        cs.check_compliance("e1", ["a"], "s2")
        matrix = cs.get_compliance_matrix()
        assert matrix["e1"]["s1"] is True
        assert matrix["e1"]["s2"] is False

    def test_empty_matrix(self, cs: CapabilityStandardization) -> None:
        assert cs.get_compliance_matrix() == {}
