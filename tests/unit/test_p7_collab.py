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
# Test P7 Collab ≡ Test
# 内涵 ≝ {Test, P7, Collab}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestP7Collab)}
# 功能 ⊢ {Test_P7, P7_Collab, Collab_Init}
# =============================================================================

"""Tests for Workstream D — Collaboration Protocols + CLI Commands.

≥ 20 tests covering:
  - GateReviewProtocol
  - RetrospectiveProtocol
  - ADRRecord
  - CollabProtocolRegistry
  - CLI module imports and callable checks
"""


from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

import time
from pathlib import Path

_root = Path(__file__).resolve().parents[2]

from organs.D_Governance.organs.collab_protocol import (
    ADRRecord,
    CollabArtifact,
    CollabProtocolRegistry,
    GateReviewProtocol,
    ProtocolType,
    RetrospectiveProtocol,
)

# =============================================================================
# GateReviewProtocol
# =============================================================================


class TestGateReviewProtocol:
    def test_evaluate_passes(self) -> None:
        gate = GateReviewProtocol(
            phase_name="Phase 7",
            test_count=110,
            test_baseline=100,
            ruff_errors=0,
            new_commits=["abc1234"],
        )
        gate.checklist = {
            "tests_increase": True,
            "ruff_clean": True,
            "no_new_failures": True,
            "commits_present": True,
            "docs_updated": True,
        }
        assert gate.evaluate() is True

    def test_evaluate_fails_ruff(self) -> None:
        gate = GateReviewProtocol(
            phase_name="Phase 7",
            test_count=110,
            test_baseline=100,
            ruff_errors=3,
            new_commits=["abc1234"],
        )
        # Build via default checklist (ruff_errors=3 → ruff_clean=False)
        result = gate.evaluate()
        assert result is False
        assert gate.checklist["ruff_clean"] is False

    def test_evaluate_fails_no_commits(self) -> None:
        gate = GateReviewProtocol(
            phase_name="Phase 7",
            test_count=110,
            test_baseline=100,
            ruff_errors=0,
            new_commits=[],  # no commits
        )
        result = gate.evaluate()
        assert result is False
        assert gate.checklist["commits_present"] is False

    def test_tests_delta(self) -> None:
        gate = GateReviewProtocol(phase_name="P7", test_count=120, test_baseline=100)
        assert gate.tests_delta == 20

    def test_tests_delta_negative(self) -> None:
        gate = GateReviewProtocol(phase_name="P7", test_count=90, test_baseline=100)
        assert gate.tests_delta == -10

    def test_format_report_contains_status_passed(self) -> None:
        gate = GateReviewProtocol(
            phase_name="Phase 7",
            test_count=110,
            test_baseline=100,
            ruff_errors=0,
            new_commits=["abc"],
        )
        gate.checklist = {
            "tests_increase": True,
            "ruff_clean": True,
            "no_new_failures": True,
            "commits_present": True,
            "docs_updated": True,
        }
        report = gate.format_report()
        assert "GATE PASSED" in report
        assert "Phase 7" in report

    def test_format_report_contains_status_failed(self) -> None:
        gate = GateReviewProtocol(
            phase_name="P7",
            test_count=80,
            test_baseline=100,
            ruff_errors=2,
        )
        report = gate.format_report()
        assert "GATE FAILED" in report

    def test_format_report_includes_notes(self) -> None:
        gate = GateReviewProtocol(
            phase_name="P7",
            notes=["Reviewed by Guardian", "All checks manual"],
        )
        gate.checklist = {"only": True}
        report = gate.format_report()
        assert "Reviewed by Guardian" in report

    def test_default_reviewer(self) -> None:
        gate = GateReviewProtocol(phase_name="P7")
        assert gate.reviewer == "@Guardian"

    def test_evaluate_populates_checklist_from_defaults(self) -> None:
        gate = GateReviewProtocol(
            phase_name="P7",
            test_count=50,
            test_baseline=40,
            ruff_errors=0,
            new_commits=["x"],
        )
        assert gate.checklist == {}
        gate.evaluate()
        assert "tests_increase" in gate.checklist


# =============================================================================
# RetrospectiveProtocol
# =============================================================================


class TestRetrospectiveProtocol:
    def test_add_principle(self) -> None:
        retro = RetrospectiveProtocol(phase_name="Phase 7")
        retro.add_principle("P-042", "Always validate browser after deploy")
        assert len(retro.principles_extracted) == 1
        assert "P-042" in retro.principles_extracted[0]
        assert "Always validate browser" in retro.principles_extracted[0]

    def test_add_action_item(self) -> None:
        retro = RetrospectiveProtocol(phase_name="Phase 7")
        retro.add_action("Write missing ADRs", owner="@Forge", due="2025-08-01")
        assert len(retro.action_items) == 1
        ai = retro.action_items[0]
        assert ai["owner"] == "@Forge"
        assert ai["due"] == "2025-08-01"

    def test_add_action_no_due(self) -> None:
        retro = RetrospectiveProtocol(phase_name="Phase 7")
        retro.add_action("Fix flaky test", owner="@Guardian")
        assert retro.action_items[0]["due"] == ""

    def test_format_markdown_contains_sections(self) -> None:
        retro = RetrospectiveProtocol(
            phase_name="Phase 7",
            what_went_well=["TDD cycle smooth"],
            what_to_improve=["Docs lagged behind"],
        )
        md = retro.format_markdown()
        assert "# Phase 7 — Retrospective" in md
        assert "进展良好" in md
        assert "待改进" in md
        assert "TDD cycle smooth" in md

    def test_format_markdown_contains_principles(self) -> None:
        retro = RetrospectiveProtocol(phase_name="P7")
        retro.add_principle("P-001", "Tests first")
        md = retro.format_markdown()
        assert "提炼原则" in md
        assert "P-001" in md

    def test_format_markdown_action_items_with_due(self) -> None:
        retro = RetrospectiveProtocol(phase_name="P7")
        retro.add_action("Ship collab protocols", owner="@Forge", due="2025-07-01")
        md = retro.format_markdown()
        assert "行动项" in md
        assert "due: 2025-07-01" in md

    def test_default_author(self) -> None:
        retro = RetrospectiveProtocol(phase_name="P7")
        assert retro.author == "@Forge"

    def test_created_at_is_recent(self) -> None:
        before = time.time()
        retro = RetrospectiveProtocol(phase_name="P7")
        after = time.time()
        assert before <= retro.created_at <= after


# =============================================================================
# ADRRecord
# =============================================================================


class TestADRRecord:
    def test_accept_changes_status(self) -> None:
        adr = ADRRecord(adr_id="ADR-016", title="Use bun over npm")
        adr.accept()
        assert adr.status == "accepted"

    def test_accept_appends_rationale(self) -> None:
        adr = ADRRecord(adr_id="ADR-016", title="Use bun over npm")
        adr.accept(rationale="Faster install times")
        assert any("Faster install times" in c for c in adr.consequences)

    def test_default_status_proposed(self) -> None:
        adr = ADRRecord(adr_id="ADR-017", title="Stdlib only")
        assert adr.status == "proposed"

    def test_format_markdown_contains_adr_id(self) -> None:
        adr = ADRRecord(
            adr_id="ADR-016",
            title="Use bun",
            context="npm is slow",
            decision="Switch to bun",
            consequences=["Faster CI"],
        )
        md = adr.format_markdown()
        assert "ADR-016" in md
        assert "Use bun" in md
        assert "## Context" in md
        assert "## Decision" in md
        assert "Faster CI" in md


# =============================================================================
# CollabArtifact
# =============================================================================


class TestCollabArtifact:
    def test_accept_changes_status(self) -> None:
        art = CollabArtifact(title="RFC-001")
        art.accept()
        assert art.status == "accepted"

    def test_reject_changes_status(self) -> None:
        art = CollabArtifact(title="RFC-002")
        art.reject(reason="Out of scope")
        assert art.status == "rejected"
        assert art.content["rejection_reason"] == "Out of scope"

    def test_default_protocol_type(self) -> None:
        art = CollabArtifact()
        assert art.protocol_type == ProtocolType.RFC


# =============================================================================
# CollabProtocolRegistry
# =============================================================================


class TestCollabProtocolRegistry:
    def test_create_gate_review(self) -> None:
        registry = CollabProtocolRegistry()
        gate = registry.create_gate_review("Phase 7", test_count=50)
        assert isinstance(gate, GateReviewProtocol)
        assert gate.phase_name == "Phase 7"
        assert gate.test_count == 50

    def test_create_retrospective(self) -> None:
        registry = CollabProtocolRegistry()
        retro = registry.create_retrospective("Phase 7", author="@Builder")
        assert isinstance(retro, RetrospectiveProtocol)
        assert retro.author == "@Builder"

    def test_create_and_get_adr(self) -> None:
        registry = CollabProtocolRegistry()
        adr = registry.create_adr("ADR-016", "Use bun", author="@Forge")
        fetched = registry.get_adr("ADR-016")
        assert fetched is adr
        assert fetched.title == "Use bun"

    def test_get_adr_missing_returns_none(self) -> None:
        registry = CollabProtocolRegistry()
        assert registry.get_adr("ADR-999") is None

    def test_list_adrs_by_status(self) -> None:
        registry = CollabProtocolRegistry()
        adr1 = registry.create_adr("ADR-001", "A")
        adr2 = registry.create_adr("ADR-002", "B")
        adr1.accept()
        result = registry.list_adrs(status="accepted")
        assert adr1 in result
        assert adr2 not in result

    def test_list_adrs_all(self) -> None:
        registry = CollabProtocolRegistry()
        registry.create_adr("ADR-001", "A")
        registry.create_adr("ADR-002", "B")
        assert len(registry.list_adrs()) == 2

    def test_register_artifact(self) -> None:
        registry = CollabProtocolRegistry()
        art = CollabArtifact(title="RFC-Test")
        registry.register_artifact(art)
        assert art in registry._artifacts


# =============================================================================
# CLI imports and callable checks
# =============================================================================


class TestCLIImports:
    def test_committee_module_importable(self) -> None:
        import bin.bos_cli.committee as committee_mod  # noqa: F401

        assert committee_mod is not None

    def test_workflow_cmd_module_importable(self) -> None:
        import bin.bos_cli.workflow_cmd as workflow_mod  # noqa: F401

        assert workflow_mod is not None

    def test_register_committee_parser_exists(self) -> None:
        from bin.bos_cli.committee import register_committee_parser

        assert callable(register_committee_parser)

    def test_register_workflow_parser_exists(self) -> None:
        from bin.bos_cli.workflow_cmd import register_workflow_parser

        assert callable(register_workflow_parser)

    def test_handle_committee_callable(self) -> None:
        from bin.bos_cli.committee import handle_committee

        assert callable(handle_committee)

    def test_handle_workflow_callable(self) -> None:
        from bin.bos_cli.workflow_cmd import handle_workflow

        assert callable(handle_workflow)

    def test_committee_parser_registers_subcommands(self) -> None:
        import argparse

        from bin.bos_cli.committee import register_committee_parser

        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="command")
        register_committee_parser(sub)
        # Should parse list-domains without error
        args = parser.parse_args(["committee", "list-domains"])
        assert args.committee_cmd == "list-domains"

    def test_workflow_parser_registers_subcommands(self) -> None:
        import argparse

        from bin.bos_cli.workflow_cmd import register_workflow_parser

        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="command")
        register_workflow_parser(sub)
        args = parser.parse_args(["workflow", "list"])
        assert args.workflow_cmd == "list"
