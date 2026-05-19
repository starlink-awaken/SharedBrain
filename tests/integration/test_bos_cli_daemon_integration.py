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
# Test Bos Cli ≡ Test
# 内涵 ≝ {Test, Bos, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosCli)}
# 功能 ⊢ {Test_Bos, Bos_Cli, Cli_Init}
# =============================================================================
import os
import subprocess
import unittest


class TestBOSCli(unittest.TestCase):
    def setUp(self):
        # Point CLI to a dummy port to simulate daemon down
        self.env = os.environ.copy()
        self.env["BOS_DAEMON_URL"] = "http://127.0.0.1:49999"

    def run_cli(self, *args):
        # Disable rich colors for easier output testing
        env = self.env.copy()
        env["TERM"] = "dumb"
        env["PYTHONPATH"] = os.getcwd()
        cmd = ["python3", "-m", "bin.bos_cli.main"] + list(args)
        return subprocess.run(cmd, env=env, capture_output=True, text=True)

    def test_status_daemon_down(self):
        result = self.run_cli("status")
        # Phase 10B: bos status is now an offline dashboard (no daemon required)
        self.assertIn("B-OS System Status", result.stdout)

    def test_swarm_nodes_daemon_down(self):
        result = self.run_cli("swarm", "nodes")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Could not connect to B-OS Gateway", result.stdout)
        self.assertIn("BOS_GATEWAY_URL", result.stdout)

    def test_help_menu(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("status", result.stdout)
        self.assertIn("swarm", result.stdout)
        self.assertIn("task", result.stdout)
        self.assertIn("memory", result.stdout)
        self.assertIn("dashboard", result.stdout)


if __name__ == "__main__":
    unittest.main()
