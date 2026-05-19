from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: bin/AGENTS.md
Layer: L3
Summary: Regression guards for the `bos knowledge` CLI group.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Knowledge Cli ≡ Test
# 内涵 ≝ {Test, Knowledge, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestKnowledgeCli)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Cli, Cli_Init}
# =============================================================================



import argparse
import importlib
import json
from unittest.mock import patch

import pytest


def test_knowledge_parser_registers_stats_subcommand() -> None:
    knowledge = importlib.import_module("bin.bos_cli.knowledge")

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    knowledge.register_knowledge_parser(subparsers)

    args = parser.parse_args(["knowledge", "stats"])
    assert args.command == "knowledge"
    assert args.knowledge_cmd == "stats"
    assert args.func is knowledge.handle_knowledge_stats


def test_knowledge_parser_registers_guide_subcommand() -> None:
    knowledge = importlib.import_module("bin.bos_cli.knowledge")

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    knowledge.register_knowledge_parser(subparsers)

    args = parser.parse_args(["knowledge", "guide", "--goal", "find-facts"])
    assert args.command == "knowledge"
    assert args.knowledge_cmd == "guide"
    assert args.goal == "find-facts"
    assert args.func is getattr(knowledge, "handle_knowledge_guide", None)


def test_knowledge_guide_text_routes_to_memory_and_health(capsys: pytest.CaptureFixture[str]) -> None:
    knowledge = importlib.import_module("bin.bos_cli.knowledge")
    guide = getattr(knowledge, "handle_knowledge_guide", None)
    if guide is None:
        pytest.fail("handle_knowledge_guide is not implemented")

    guide(argparse.Namespace(goal="find-facts", json=False))

    output = capsys.readouterr().out
    assert "Knowledge Guide" in output
    assert "bos memory query" in output
    assert "bos knowledge health" in output
    assert "bos knowledge doctor --goal find-facts" in output


def test_knowledge_parser_registers_doctor_subcommand() -> None:
    knowledge = importlib.import_module("bin.bos_cli.knowledge")

    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command")

    knowledge.register_knowledge_parser(subparsers)

    args = parser.parse_args(["knowledge", "doctor", "--goal", "find-facts"])
    assert args.command == "knowledge"
    assert args.knowledge_cmd == "doctor"
    assert args.goal == "find-facts"
    assert args.func is getattr(knowledge, "handle_knowledge_doctor", None)


def test_knowledge_doctor_text_routes_to_next_command(
    capsys: pytest.CaptureFixture[str],
    tmp_path,
) -> None:
    knowledge = importlib.import_module("bin.bos_cli.knowledge")
    doctor = getattr(knowledge, "handle_knowledge_doctor", None)
    if doctor is None:
        pytest.fail("handle_knowledge_doctor is not implemented")

    fake_paths = {
        "hot": tmp_path / "memory.db",
        "warm": tmp_path / "warm.db",
        "cold": tmp_path / "fact_graph.db",
        "kg": tmp_path / "nks_graph.db",
        "embedding_cache": tmp_path / "embedding_cache.db",
        "roles": tmp_path / "roles.db",
    }
    fake_paths["warm"].touch()
    fake_paths["cold"].touch()

    with patch.object(knowledge, "_memory_db_defaults", return_value=fake_paths), patch.object(
        knowledge,
        "_load_knowledge_health_snapshot",
        return_value={"is_healthy": True},
    ), patch.object(
        knowledge,
        "_load_knowledge_history_entries",
        return_value=[{"timestamp": 1}],
    ):
        doctor(argparse.Namespace(goal="find-facts", json=False))

    output = capsys.readouterr().out
    assert "Journey: knowledge" in output
    assert "Status: pass" in output
    assert 'bos memory query "D-Execution"' in output
    assert "bos knowledge health" in output


def test_knowledge_doctor_warns_when_fact_sources_are_missing(
    capsys: pytest.CaptureFixture[str],
    tmp_path,
) -> None:
    knowledge = importlib.import_module("bin.bos_cli.knowledge")
    doctor = getattr(knowledge, "handle_knowledge_doctor", None)
    if doctor is None:
        pytest.fail("handle_knowledge_doctor is not implemented")

    fake_paths = {
        "hot": tmp_path / "memory.db",
        "warm": tmp_path / "warm.db",
        "cold": tmp_path / "fact_graph.db",
        "kg": tmp_path / "nks_graph.db",
        "embedding_cache": tmp_path / "embedding_cache.db",
        "roles": tmp_path / "roles.db",
    }
    fake_paths["warm"].touch()

    with patch.object(knowledge, "_memory_db_defaults", return_value=fake_paths):
        doctor(argparse.Namespace(goal="find-facts", json=False))

    output = capsys.readouterr().out
    assert "Status: warn" in output
    assert "Warm memory snapshot present." in output
    assert "Cold fact graph snapshot missing." in output
    assert "bos knowledge health" in output


def test_knowledge_doctor_fails_when_all_fact_sources_are_missing(
    capsys: pytest.CaptureFixture[str],
    tmp_path,
) -> None:
    knowledge = importlib.import_module("bin.bos_cli.knowledge")
    doctor = getattr(knowledge, "handle_knowledge_doctor", None)
    if doctor is None:
        pytest.fail("handle_knowledge_doctor is not implemented")

    fake_paths = {
        "hot": tmp_path / "memory.db",
        "warm": tmp_path / "warm.db",
        "cold": tmp_path / "fact_graph.db",
        "kg": tmp_path / "nks_graph.db",
        "embedding_cache": tmp_path / "embedding_cache.db",
        "roles": tmp_path / "roles.db",
    }

    with patch.object(knowledge, "_memory_db_defaults", return_value=fake_paths):
        doctor(argparse.Namespace(goal="find-facts", json=False))

    output = capsys.readouterr().out
    assert "Status: fail" in output
    assert "Both offline fact sources are missing." in output
    assert "Next suggested command: bos knowledge health" in output


def test_knowledge_doctor_fails_when_graph_is_unhealthy(
    capsys: pytest.CaptureFixture[str],
    tmp_path,
) -> None:
    knowledge = importlib.import_module("bin.bos_cli.knowledge")
    doctor = getattr(knowledge, "handle_knowledge_doctor", None)
    if doctor is None:
        pytest.fail("handle_knowledge_doctor is not implemented")

    fake_paths = {
        "hot": tmp_path / "memory.db",
        "warm": tmp_path / "warm.db",
        "cold": tmp_path / "fact_graph.db",
        "kg": tmp_path / "nks_graph.db",
        "embedding_cache": tmp_path / "embedding_cache.db",
        "roles": tmp_path / "roles.db",
    }
    fake_paths["warm"].touch()
    fake_paths["cold"].touch()

    with patch.object(knowledge, "_memory_db_defaults", return_value=fake_paths), patch.object(
        knowledge,
        "_load_knowledge_health_snapshot",
        return_value={"is_healthy": False},
    ), patch.object(
        knowledge,
        "_load_knowledge_history_entries",
        return_value=[{"timestamp": 1}],
    ):
        doctor(argparse.Namespace(goal="find-facts", json=False))

    output = capsys.readouterr().out
    assert "Status: fail" in output
    assert "Knowledge graph health check is failing." in output
    assert "Next suggested command: bos knowledge health" in output


def test_knowledge_doctor_warns_when_history_is_empty(
    capsys: pytest.CaptureFixture[str],
    tmp_path,
) -> None:
    knowledge = importlib.import_module("bin.bos_cli.knowledge")
    doctor = getattr(knowledge, "handle_knowledge_doctor", None)
    if doctor is None:
        pytest.fail("handle_knowledge_doctor is not implemented")

    fake_paths = {
        "hot": tmp_path / "memory.db",
        "warm": tmp_path / "warm.db",
        "cold": tmp_path / "fact_graph.db",
        "kg": tmp_path / "nks_graph.db",
        "embedding_cache": tmp_path / "embedding_cache.db",
        "roles": tmp_path / "roles.db",
    }
    fake_paths["warm"].touch()
    fake_paths["cold"].touch()

    with patch.object(knowledge, "_memory_db_defaults", return_value=fake_paths), patch.object(
        knowledge,
        "_load_knowledge_health_snapshot",
        return_value={"is_healthy": True},
    ), patch.object(
        knowledge,
        "_load_knowledge_history_entries",
        return_value=[],
    ):
        doctor(argparse.Namespace(goal="find-facts", json=False))

    output = capsys.readouterr().out
    assert "Status: warn" in output
    assert "No recent knowledge history is available." in output
    assert 'Next suggested command: bos memory query "D-Execution"' in output


def test_knowledge_doctor_json_keeps_public_keys(capsys: pytest.CaptureFixture[str], tmp_path) -> None:
    knowledge = importlib.import_module("bin.bos_cli.knowledge")

    fake_paths = {
        "hot": tmp_path / "memory.db",
        "warm": tmp_path / "warm.db",
        "cold": tmp_path / "fact_graph.db",
        "kg": tmp_path / "nks_graph.db",
        "embedding_cache": tmp_path / "embedding_cache.db",
        "roles": tmp_path / "roles.db",
    }

    with patch.object(knowledge, "_memory_db_defaults", return_value=fake_paths):
        knowledge.handle_knowledge_doctor(argparse.Namespace(goal="find-facts", json=True))

    payload = json.loads(capsys.readouterr().out)
    assert set(payload) == {
        "journey",
        "status",
        "ready_checks",
        "blocking_findings",
        "next_suggested_command",
        "fix_hint",
    }
