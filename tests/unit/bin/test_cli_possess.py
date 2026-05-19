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
# Test Cli Possess ≡ Test
# 内涵 ≝ {Test, Cli, Possess}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCliPossess)}
# 功能 ⊢ {Test_Cli, Cli_Possess, Possess_Init}
# =============================================================================
import json
import os
import sys
import types
from unittest.mock import patch

import pytest
import yaml

import bin.bos_cli.main as cli_main
from bin.bos_cli.main import main


def test_cli_possess_command(tmp_path):
    # Create a dummy soul file
    soul_file = tmp_path / "my_soul.yaml"
    soul_data = {
        "identity": {"name": "TestRole", "role_id": "role_test_001"},
        "capabilities": ["test"],
    }
    soul_file.write_text(yaml.dump(soul_data))

    # Mock the api_client.make_request response
    with patch("bin.bos_cli.main.make_request") as mock_make_request:
        mock_make_request.return_value = {"status": "success", "session_id": "mock-session-123"}

        # Simulate running: bos_cli possess /path/to/soul.yaml
        with patch("sys.argv", ["bos_cli", "possess", str(soul_file)]):
            main()

        # Verify local session file creation
        session_file = os.path.join(os.getcwd(), ".bos_session")
        assert os.path.exists(session_file)
        with open(session_file) as f:
            data = json.load(f)
            assert data["session_id"] == "mock-session-123"
            assert data["role_id"] == "role_test_001"

    # Cleanup
    if os.path.exists(session_file):
        os.remove(session_file)


def test_cli_possess_prefers_manager_runtime_projection(
    tmp_path, monkeypatch: pytest.MonkeyPatch
):
    soul_file = tmp_path / "projection_soul.yaml"
    soul_file.write_text(
        yaml.dump(
            {
                "identity": {
                    "name": "ProjectionRole",
                    "role_id": "role_projection_001",
                },
                "capabilities": ["legacy-capability"],
                "constraints": ["legacy-constraint"],
            }
        )
    )

    session_file = tmp_path / ".bos_session"
    printed: list[str] = []
    fake_module = types.ModuleType("organs.D_Gateway.organs.possession_manager")

    class PossessionError(Exception):
        pass

    class _FakeSession:
        session_id = "local-session-projection"

        def role_context(self):
            raise AssertionError("handle_possess should prefer runtime projection over role_context()")

    class PossessionManager:
        def enter_possession(self, soul_data):
            assert soul_data["identity"]["role_id"] == "role_projection_001"
            return _FakeSession()

        def get_current_runtime_projection(self):
            return {
                "session_id": "local-session-projection",
                "state": "POSSESSED",
                "node_identity": {
                    "node_id": "projection-node",
                    "role_id": "role_projection_001",
                    "governance_scope": "cockpit",
                },
                "role_context": {
                    "role_id": "role_projection_001",
                    "capabilities": ["projected-capability-a", "projected-capability-b"],
                    "constraints": ["projected-constraint"],
                    "governance_scope": "cockpit",
                },
            }

    fake_module.PossessionError = PossessionError
    fake_module.PossessionManager = PossessionManager

    monkeypatch.setitem(
        sys.modules,
        "organs.D_Gateway.organs.possession_manager",
        fake_module,
    )
    monkeypatch.setattr(cli_main, "SESSION_FILE", str(session_file))
    monkeypatch.setattr(cli_main, "print_info", lambda msg: printed.append(str(msg)))
    monkeypatch.setattr(cli_main, "print_success", lambda msg: printed.append(str(msg)))
    monkeypatch.setattr(
        cli_main,
        "make_request",
        lambda *_args, **_kwargs: {"status": "success", "session_id": "daemon-session-123"},
    )

    with patch("sys.argv", ["bos_cli", "possess", str(soul_file)]):
        main()

    assert session_file.exists()
    saved = json.loads(session_file.read_text())
    assert saved["session_id"] == "daemon-session-123"
    assert saved["role_id"] == "role_projection_001"
    assert any("2 capability(-ies), 1 constraint(s)" in line for line in printed)


def test_cli_possess_persists_runtime_projection_in_session_file(
    tmp_path, monkeypatch: pytest.MonkeyPatch
):
    soul_file = tmp_path / "projection_session.yaml"
    soul_file.write_text(
        yaml.dump(
            {
                "identity": {
                    "name": "ProjectionSession",
                    "role_id": "role_projection_session",
                },
            }
        )
    )

    session_file = tmp_path / ".bos_session"
    fake_module = types.ModuleType("organs.D_Gateway.organs.possession_manager")

    class PossessionError(Exception):
        pass

    class _FakeSession:
        session_id = "local-projection-session"

        def runtime_projection(self):
            return {
                "session_id": "local-projection-session",
                "state": "POSSESSED",
                "node_identity": {
                    "node_id": "projection-node",
                    "role_id": "role_projection_session",
                    "owner_id": "@Prime",
                    "governance_scope": "cockpit",
                },
                "role_context": {
                    "role_id": "role_projection_session",
                    "governance_scope": "cockpit",
                    "cockpit_mode": True,
                },
            }

    class PossessionManager:
        def enter_possession(self, _soul_data):
            return _FakeSession()

        def get_current_runtime_projection(self):
            return _FakeSession().runtime_projection()

    fake_module.PossessionError = PossessionError
    fake_module.PossessionManager = PossessionManager

    monkeypatch.setitem(
        sys.modules,
        "organs.D_Gateway.organs.possession_manager",
        fake_module,
    )
    monkeypatch.setattr(cli_main, "SESSION_FILE", str(session_file))
    monkeypatch.setattr(cli_main, "print_info", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(cli_main, "print_success", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(
        cli_main,
        "make_request",
        lambda *_args, **_kwargs: {"status": "success", "session_id": "daemon-session-projection"},
    )

    with patch("sys.argv", ["bos_cli", "possess", str(soul_file)]):
        main()

    saved = json.loads(session_file.read_text())
    assert saved["session_id"] == "daemon-session-projection"
    assert saved["role_id"] == "role_projection_session"
    assert saved["runtime_projection"]["state"] == "POSSESSED"
    assert saved["runtime_projection"]["node_identity"]["governance_scope"] == "cockpit"
    assert saved["runtime_projection"]["role_context"]["cockpit_mode"] is True
    assert saved["updated_at"] > 0
    assert saved["source"] == "bos possess"


def test_cli_unpossess_rehydrates_soul_data_from_runtime_projection(
    tmp_path, monkeypatch: pytest.MonkeyPatch
):
    session_file = tmp_path / ".bos_session"
    session_file.write_text(
        json.dumps(
            {
                "session_id": "daemon-session-unpossess",
                "role_id": "role_unpossess_projection",
                "runtime_projection": {
                    "session_id": "daemon-session-unpossess",
                    "state": "POSSESSED",
                    "node_identity": {
                        "node_id": "projection-node",
                        "role_id": "role_unpossess_projection",
                        "owner_id": "@Prime",
                        "parent_node_id": "cockpit-root",
                        "governance_scope": "cockpit",
                    },
                    "hive_id": "personal-hive",
                    "sovereignty_level": "root-delegated",
                    "control_plane": "cockpit",
                    "controller_session_id": "daemon-session-unpossess",
                    "controller_node_id": "projection-node",
                    "role_context": {
                        "role_id": "role_unpossess_projection",
                        "persona": "Projection Persona",
                        "capabilities": ["audit.read", "audit.write"],
                        "constraints": ["read_only_production"],
                        "cockpit_mode": True,
                        "governance_scope": "cockpit",
                    },
                },
            }
        )
    )

    fake_module = types.ModuleType("organs.D_Gateway.organs.possession_manager")
    observed: dict[str, object] = {}

    class PossessionError(Exception):
        pass

    class PossessionManager:
        def __init__(self):
            self._session = None

        def exit_possession(self, session_id):
            observed["session_id"] = session_id
            observed["soul_data"] = self._session.soul_data

    fake_module.PossessionError = PossessionError
    fake_module.PossessionManager = PossessionManager

    monkeypatch.setitem(
        sys.modules,
        "organs.D_Gateway.organs.possession_manager",
        fake_module,
    )
    monkeypatch.setattr(cli_main, "SESSION_FILE", str(session_file))
    monkeypatch.setattr(cli_main, "print_info", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(cli_main, "print_success", lambda *_args, **_kwargs: None)

    with patch("sys.argv", ["bos_cli", "unpossess"]):
        main()

    soul_data = observed["soul_data"]
    assert observed["session_id"] == "daemon-session-unpossess"
    assert soul_data["identity"]["role_id"] == "role_unpossess_projection"
    assert soul_data["identity"]["owner_id"] == "@Prime"
    assert soul_data["identity"]["parent_node_id"] == "cockpit-root"
    assert soul_data["identity"]["hive_id"] == "personal-hive"
    assert soul_data["identity"]["governance_scope"] == "cockpit"
    assert soul_data["identity"]["sovereignty_level"] == "root-delegated"
    assert soul_data["identity"]["cockpit_mode"] is True
    assert soul_data["identity"]["control_plane"] == "cockpit"
    assert soul_data["identity"]["controller_session_id"] == "daemon-session-unpossess"
    assert soul_data["identity"]["controller_node_id"] == "projection-node"
    assert soul_data["identity"]["persona"] == "Projection Persona"
    assert soul_data["identity"]["capabilities"] == ["audit.read", "audit.write"]
    assert soul_data["constraints"] == ["read_only_production"]
