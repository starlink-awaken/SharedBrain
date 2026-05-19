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
# Test Ecosystem Cmd ≡ Test
# 内涵 ≝ {Test, Ecosystem, Cmd}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestEcosystemCmd)}
# 功能 ⊢ {Test_Ecosystem, Ecosystem_Cmd, Cmd_Init}
# =============================================================================

# ---
# domain: bin
# layer: unit
# status: active
# ---

import argparse
import json
from argparse import Namespace
from dataclasses import replace
from pathlib import Path

import pytest

from bin.bos_cli import ecosystem_cmd


def _doctor_surface_packet(**overrides: object) -> ecosystem_cmd.SurfacePacket:
    payload: dict[str, object] = {
        "surface": "plugin",
        "journey_id": "journey-plugin",
        "primary_actor": "builder",
        "entrypoint": "docs/plugin/entrypoint.md",
        "starter_sample_ref": "config/plugins/examples/file_reader",
        "starter_mode": "directory_sample",
        "starter_steps": ["copy the starter packet"],
        "smoke_commands": ["bos ecosystem show plugin"],
        "success_condition": "starter boots cleanly",
        "fallback_target": "runtime_core",
        "rollback_ref": "docs/plugin/rollback.md",
        "readiness_ref": "docs/plugin/readiness.md",
        "proof_bundle_ref": "docs/plugin/proof-bundle.md",
        "proof_artifacts": ["proof/plugin/smoke.log"],
        "boundary_note": "keep runtime core untouched",
        "choose_when": "you need plugin isolation",
        "starter_outcome": "a working plugin starter",
        "next_actions": ["run smoke checks"],
        "risk_note": "watch rollback posture",
        "adoption_class": "recommended-default-trial",
        "readiness_level": "r1-pilot",
    }
    payload.update(overrides)
    return ecosystem_cmd.SurfacePacket(**payload)


def _write_ref(root: Path, ref: str, *, content: str = "ok\n") -> None:
    path = root / ref
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _materialize_doctor_contract(
    root: Path,
    packet: ecosystem_cmd.SurfacePacket,
    *,
    starter_as_file: bool = False,
    include_starter_readme: bool = True,
    missing_proof_artifacts: tuple[str, ...] = (),
) -> None:
    for ref in (
        packet.entrypoint,
        packet.rollback_ref,
        packet.readiness_ref,
        packet.proof_bundle_ref,
    ):
        _write_ref(root, ref)

    starter_path = root / packet.starter_sample_ref
    if starter_as_file:
        _write_ref(root, packet.starter_sample_ref)
    else:
        starter_path.mkdir(parents=True, exist_ok=True)
        if include_starter_readme:
            _write_ref(root, f"{packet.starter_sample_ref}/README.md", content="# starter\n")

    for ref in packet.proof_artifacts:
        if ref not in missing_proof_artifacts:
            _write_ref(root, ref)


def test_register_ecosystem_parser_registers_list_show_and_doctor() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    ecosystem_cmd.register_ecosystem_parser(subparsers)

    list_args = parser.parse_args(["ecosystem", "list"])
    show_args = parser.parse_args(["ecosystem", "show", "plugin"])
    doctor_args = parser.parse_args(["ecosystem", "doctor", "--surface", "mcp"])

    assert list_args.command == "ecosystem"
    assert list_args.ecosystem_cmd == "list"
    assert show_args.surface == "plugin"
    assert doctor_args.surface == "mcp"


def test_register_ecosystem_parser_accepts_json_flag_after_subcommand() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    ecosystem_cmd.register_ecosystem_parser(subparsers)

    list_args = parser.parse_args(["ecosystem", "list", "--json"])
    show_args = parser.parse_args(["ecosystem", "show", "plugin", "--json"])
    doctor_args = parser.parse_args(["ecosystem", "doctor", "--surface", "mcp", "--json"])

    assert list_args.json is True
    assert show_args.json is True
    assert doctor_args.json is True


def test_register_ecosystem_parser_registers_recommend() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    ecosystem_cmd.register_ecosystem_parser(subparsers)

    args = parser.parse_args(["ecosystem", "recommend", "--use-case", "local_extension"])

    assert args.command == "ecosystem"
    assert args.ecosystem_cmd == "recommend"
    assert args.use_case == "local_extension"


def test_load_surface_packet_reads_manifest_and_enrichment_truths() -> None:
    packet = ecosystem_cmd.load_surface_packet("plugin")

    assert packet.surface == "plugin"
    assert packet.primary_actor == "builder"
    assert packet.adoption_class == "recommended-default-trial"
    assert packet.readiness_level == "r1-pilot"
    assert "bos ext validate ./my-extension" in packet.smoke_commands


def test_load_surface_packet_rejects_unknown_surface() -> None:
    with pytest.raises(ValueError, match="Unknown ecosystem surface"):
        ecosystem_cmd.load_surface_packet("unknown")


def test_load_recommendation_packet_rejects_unknown_use_case() -> None:
    with pytest.raises(ValueError, match="Unknown ecosystem use case"):
        ecosystem_cmd.load_recommendation_packet("mystery_case")


def test_handle_ecosystem_list_json_outputs_surface_summary(
    capsys: pytest.CaptureFixture[str],
) -> None:
    ecosystem_cmd.handle_ecosystem(Namespace(ecosystem_cmd="list", json=True))

    payload = json.loads(capsys.readouterr().out)

    assert {item["surface"] for item in payload["surfaces"]} == {"plugin", "mcp", "federation"}
    assert payload["runtime_core_default_path"]


def test_handle_ecosystem_show_json_outputs_single_surface_packet(
    capsys: pytest.CaptureFixture[str],
) -> None:
    ecosystem_cmd.handle_ecosystem(Namespace(ecosystem_cmd="show", surface="plugin", json=True))

    payload = json.loads(capsys.readouterr().out)

    assert payload["surface"] == "plugin"
    assert payload["starter_sample_ref"] == "config/plugins/examples/file_reader/"
    assert payload["boundary_note"]


def test_handle_ecosystem_show_json_includes_guided_fields(
    capsys: pytest.CaptureFixture[str],
) -> None:
    ecosystem_cmd.handle_ecosystem(Namespace(ecosystem_cmd="show", surface="plugin", json=True))

    payload = json.loads(capsys.readouterr().out)

    assert payload["choose_when"]
    assert payload["starter_outcome"]
    assert len(payload["next_actions"]) == 3
    assert payload["risk_note"]


def test_handle_ecosystem_show_text_outputs_guided_sections(
    capsys: pytest.CaptureFixture[str],
) -> None:
    ecosystem_cmd.handle_ecosystem(Namespace(ecosystem_cmd="show", surface="plugin", json=False))

    output = capsys.readouterr().out

    assert "plugin (" in output
    assert "Choose this when:" in output
    assert "Start here:" in output
    assert "Do these next:" in output
    assert "Smoke path:" in output
    assert "Rollback / boundary:" in output
    assert "Trust signals:" in output


def test_handle_ecosystem_doctor_json_reports_pass_for_current_truths(
    capsys: pytest.CaptureFixture[str],
) -> None:
    ecosystem_cmd.handle_ecosystem(Namespace(ecosystem_cmd="doctor", surface=None, json=True))

    payload = json.loads(capsys.readouterr().out)

    assert payload["status"] == "pass"
    assert payload["checked_surfaces"] == ["federation", "mcp", "plugin"]
    assert payload["violations"] == []


def test_handle_ecosystem_doctor_json_reports_next_suggested_command(
    capsys: pytest.CaptureFixture[str],
) -> None:
    ecosystem_cmd.handle_ecosystem(Namespace(ecosystem_cmd="doctor", surface="plugin", json=True))

    payload = json.loads(capsys.readouterr().out)

    assert payload["status"] == "pass"
    assert payload["next_suggested_command"] == "bos ecosystem show plugin"


def test_handle_ecosystem_doctor_json_fails_when_directory_starter_ref_is_a_file(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    packet = _doctor_surface_packet(starter_sample_ref="config/plugins/examples/file_reader.py")
    _materialize_doctor_contract(tmp_path, packet, starter_as_file=True)
    monkeypatch.setattr(ecosystem_cmd, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(ecosystem_cmd, "load_surface_packet", lambda _surface: packet)

    ecosystem_cmd.handle_ecosystem(Namespace(ecosystem_cmd="doctor", surface="plugin", json=True))

    payload = json.loads(capsys.readouterr().out)

    assert payload["status"] == "fail"
    assert any(item["ref_kind"] == "starter_sample_ref" for item in payload["violations"])


def test_handle_ecosystem_doctor_json_fails_when_proof_artifact_is_missing(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    packet = _doctor_surface_packet(
        proof_artifacts=["proof/plugin/smoke.log", "proof/plugin/screenshot.png"]
    )
    _materialize_doctor_contract(
        tmp_path,
        packet,
        missing_proof_artifacts=("proof/plugin/screenshot.png",),
    )
    monkeypatch.setattr(ecosystem_cmd, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(ecosystem_cmd, "load_surface_packet", lambda _surface: packet)

    ecosystem_cmd.handle_ecosystem(Namespace(ecosystem_cmd="doctor", surface="plugin", json=True))

    payload = json.loads(capsys.readouterr().out)

    assert payload["status"] == "fail"
    assert any(item["ref_kind"] == "proof_artifact" for item in payload["violations"])


def test_handle_ecosystem_doctor_json_fails_when_directory_starter_lacks_readme(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    packet = _doctor_surface_packet()
    _materialize_doctor_contract(tmp_path, packet, include_starter_readme=False)
    monkeypatch.setattr(ecosystem_cmd, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(ecosystem_cmd, "load_surface_packet", lambda _surface: packet)

    ecosystem_cmd.handle_ecosystem(Namespace(ecosystem_cmd="doctor", surface="plugin", json=True))

    payload = json.loads(capsys.readouterr().out)

    assert payload["status"] == "fail"
    assert any("README" in item["reason"] for item in payload["violations"])


@pytest.mark.parametrize(
    ("field_name", "invalid_value"),
    [
        ("starter_steps", []),
        ("starter_steps", "copy the starter packet"),
        ("smoke_commands", []),
        ("smoke_commands", "bos ecosystem show plugin"),
        ("next_actions", []),
        ("next_actions", "run smoke checks"),
    ],
)
def test_handle_ecosystem_doctor_json_fails_when_surface_packet_list_fields_are_empty_or_malformed(
    field_name: str,
    invalid_value: object,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    packet = replace(_doctor_surface_packet(), **{field_name: invalid_value})
    _materialize_doctor_contract(tmp_path, packet)
    monkeypatch.setattr(ecosystem_cmd, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(ecosystem_cmd, "load_surface_packet", lambda _surface: packet)

    ecosystem_cmd.handle_ecosystem(Namespace(ecosystem_cmd="doctor", surface="plugin", json=True))

    payload = json.loads(capsys.readouterr().out)

    assert payload["status"] == "fail"
    assert any(field_name in item["reason"] for item in payload["violations"])


def test_handle_ecosystem_doctor_json_reports_fix_hints_for_missing_refs(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(ecosystem_cmd, "PROJECT_ROOT", tmp_path)

    ecosystem_cmd.handle_ecosystem(Namespace(ecosystem_cmd="doctor", surface="plugin", json=True))

    payload = json.loads(capsys.readouterr().out)

    assert payload["status"] == "fail"
    assert payload["violations"]
    assert all(item["fix_hint"] for item in payload["violations"])
    assert all(item["ref_kind"] for item in payload["violations"])


def test_handle_ecosystem_recommend_json_returns_plugin_recommendation(
    capsys: pytest.CaptureFixture[str],
) -> None:
    ecosystem_cmd.handle_ecosystem(
        Namespace(ecosystem_cmd="recommend", use_case="local_extension", json=True)
    )

    payload = json.loads(capsys.readouterr().out)

    assert payload["recommended_target"] == "plugin"
    assert payload["recommended_surface"] == "plugin"
    assert payload["rationale"]
    assert payload["why_not"]
    assert payload["next_suggested_command"] == "bos ecosystem show plugin"


def test_handle_ecosystem_recommend_json_returns_runtime_core_outcome(
    capsys: pytest.CaptureFixture[str],
) -> None:
    ecosystem_cmd.handle_ecosystem(
        Namespace(ecosystem_cmd="recommend", use_case="stay_core", json=True)
    )

    payload = json.loads(capsys.readouterr().out)

    assert payload["recommended_target"] == "runtime_core"
    assert payload["recommended_surface"] is None
    assert payload["runtime_core_default_path"]


def test_handle_ecosystem_recommend_text_outputs_decision_sections(
    capsys: pytest.CaptureFixture[str],
) -> None:
    ecosystem_cmd.handle_ecosystem(
        Namespace(ecosystem_cmd="recommend", use_case="external_bridge", json=False)
    )

    output = capsys.readouterr().out

    assert "Recommendation:" in output
    assert "Choose this when:" in output
    assert "Why not the others:" in output
    assert "Rollout posture:" in output
    assert "Next suggested command:" in output
