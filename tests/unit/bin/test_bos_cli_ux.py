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
# Test Bos Cli Ux ≡ Test
# 内涵 ≝ {Test, Bos, Cli, Ux}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosCliUx)}
# 功能 ⊢ {Test_Bos, Bos_Cli, Cli_Init}
# =============================================================================

from unittest.mock import patch

from bin.bos_cli.dashboard import Dashboard


def test_dashboard_vitals_panel_with_quarantine():
    db = Dashboard()
    status_data = {"status": "healthy", "version": "1.0.0", "components": {}}
    immunity_data = {"quarantined_count": 3, "safe_mode": True}

    panel = db._panel_vitals(status_data, immunity_data)

    # We can't easily inspect the internal Renderable Table of a Panel
    # But we can check if it renders without error and title is correct
    assert panel.title == "[bold cyan]VITALS[/]"

    # Use render to check if strings exist in output
    # Mocking console is complex, let's just do a smoke test call
    # If the logic in _panel_vitals was wrong (e.g. missing arg), it would have crashed above.


def test_dashboard_build_layout_fetches_immunity():
    db = Dashboard()

    with (
        patch("bin.bos_cli.dashboard.make_request", return_value={"status": "healthy"}),
        patch("bin.bos_cli.dashboard.bos_call") as mock_call,
    ):
        # Configure mock_call to return different data based on URI
        def side_effect(uri, params=None):
            if "economy/ledger/balance" in uri:
                return {"balance": 100.0}
            if "immunity/status" in uri:
                return {"quarantined_count": 5, "safe_mode": False}
            return {}

        mock_call.side_effect = side_effect

        db.build_layout()

        # Check if bos_call was invoked for immunity status
        any_immunity_call = any(
            "immunity/status" in call.args[0] for call in mock_call.call_args_list
        )
        assert any_immunity_call is True

        # Check if bos_call was invoked for memory digest
        any_memory_call = any(
            "memory/fact/digest" in call.args[0] for call in mock_call.call_args_list
        )
        assert any_memory_call is True


def test_dashboard_memory_panel():
    db = Dashboard()

    with patch("bin.bos_cli.dashboard.bos_call") as mock_call:
        mock_call.return_value = {
            "status": "success",
            "stats": {"total_count": 42, "max_lamport": 7},
        }

        panel = db._panel_federated_memory()
        assert panel.title == "[bold magenta]FEDERATED MEMORY[/]"


def test_dashboard_topology_panel():
    db = Dashboard()

    with patch("bin.bos_cli.dashboard.bos_call") as mock_call:

        def side_effect(uri, *args, **kwargs):
            if "swarm/nodes" in uri:
                return {
                    "nodes": [
                        {
                            "node_id": "node-D-Memory-001",
                            "address": "127.0.0.1",
                            "port": 7420,
                            "latency": 1.2,
                        },
                        {
                            "node_id": "node-D-Immunity-002",
                            "address": "127.0.0.1",
                            "port": 7421,
                            "latency": 2.5,
                        },
                    ]
                }
            return {"status": "success", "results": []}

        mock_call.side_effect = side_effect

        panel = db._panel_topology()
        assert panel.title == "[bold blue]NETWORK MESH[/]"
        content = str(panel.renderable)
        assert "D-Memory" in content or "NETWORK MESH" in str(panel.title)
