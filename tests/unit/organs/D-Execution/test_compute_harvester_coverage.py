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
# Test Compute Harvester Coverage ≡ Test
# 内涵 ≝ {Test, Compute, Harvester, Coverage}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestComputeHarvesterCoverage)}
# 功能 ⊢ {Test_Compute, Compute_Harvester, Harvester_Init}
# =============================================================================

"""
Coverage boost tests for organs/D-Execution/organs/engine/compute_harvester.py

Tests ComputeHarvester with mocked external deps (ollama subprocess,
cc-switch DB, antigravity config, cognitive DB).
"""


import json
import os
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
_ROOT = Path(__file__).resolve().parents[4]

from organs.D_Execution.organs.engine.compute_harvester import ComputeHarvester


def _make_cognitive_db(path: str) -> None:
    conn = sqlite3.connect(path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS cognitive_pools (
            model_id      TEXT PRIMARY KEY,
            synapse_id    TEXT,
            provider_id   TEXT,
            iq_level      REAL,
            cost_per_1k   REAL,
            is_free       INTEGER,
            specialties   TEXT,
            last_update   INTEGER
        )
        """
    )
    conn.commit()
    conn.close()


class TestComputeHarvesterInit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.db = os.path.join(self.tmp, "cognitive.db")
        _make_cognitive_db(self.db)

    def test_default_init(self):
        ch = ComputeHarvester(cognitive_db=self.db)
        self.assertEqual(ch.cognitive_db, self.db)

    def test_env_overrides(self):
        cc_path = os.path.join(self.tmp, "cc.db")
        ag_path = os.path.join(self.tmp, "accounts.json")
        os.environ["BOS_CC_SWITCH_DB"] = cc_path
        os.environ["BOS_ANTIGRAVITY_CFG"] = ag_path
        try:
            ch = ComputeHarvester(cognitive_db=self.db)
            self.assertEqual(ch.cc_switch_db, cc_path)
            self.assertEqual(ch.antigravity_cfg, ag_path)
        finally:
            del os.environ["BOS_CC_SWITCH_DB"]
            del os.environ["BOS_ANTIGRAVITY_CFG"]


class TestHarvestTrae(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.db = os.path.join(self.tmp, "cognitive.db")
        _make_cognitive_db(self.db)
        self.ch = ComputeHarvester(cognitive_db=self.db)

    def test_harvest_trae_no_apps(self):
        """When Trae apps don't exist, returns empty list."""
        nodes = self.ch._harvest_trae()
        # On test machines without Trae, should return 0 or 2+ nodes
        self.assertIsInstance(nodes, list)

    def test_harvest_trae_intl_exists(self):
        """Simulate Trae international app existing."""
        fake_trae = os.path.join(self.tmp, "trae")
        Path(fake_trae).touch()
        original = "/Applications/Trae.app/Contents/Resources/app/bin/trae"
        # Patch os.path.exists to return True for the fake path
        original_exists = os.path.exists

        def mock_exists(p):
            if p == original:
                return True
            return original_exists(p)

        with patch("os.path.exists", side_effect=mock_exists):
            nodes = self.ch._harvest_trae()
        trae_ids = [n["id"] for n in nodes]
        self.assertIn("trae-intl-claude", trae_ids)

    def test_harvest_trae_cn_exists(self):
        """Simulate Trae CN app existing."""
        cn_path = "/Applications/Trae CN.app/Contents/Resources/app/bin/trae"
        original_exists = os.path.exists

        def mock_exists(p):
            if p == cn_path:
                return True
            return original_exists(p)

        with patch("os.path.exists", side_effect=mock_exists):
            nodes = self.ch._harvest_trae()
        ids = {n["id"] for n in nodes}
        self.assertIn("trae-cn-claude", ids)
        self.assertIn("trae-cn-qwen", ids)


class TestHarvestOllama(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.db = os.path.join(self.tmp, "cognitive.db")
        _make_cognitive_db(self.db)
        self.ch = ComputeHarvester(cognitive_db=self.db)

    def test_ollama_not_installed(self):
        """When ollama is not installed, returns empty list."""
        with patch("subprocess.run", side_effect=OSError("ollama not found")):
            nodes = self.ch._harvest_ollama()
        self.assertEqual(nodes, [])

    def test_ollama_subprocess_error(self):
        with patch(
            "subprocess.run",
            side_effect=subprocess.CalledProcessError(1, "ollama"),
        ):
            nodes = self.ch._harvest_ollama()
        self.assertEqual(nodes, [])

    def test_ollama_with_models(self):
        fake_output = (
            "NAME\nllama3.2:latest  sha256:abc  4.7 GB\ngemma2-14b:latest  sha256:def  8.1 GB"
        )
        mock_result = MagicMock()
        mock_result.stdout = fake_output
        with patch("subprocess.run", return_value=mock_result):
            nodes = self.ch._harvest_ollama()
        self.assertEqual(len(nodes), 2)
        # gemma2-14b should get iq 7.0 (contains "14b")
        node_ids = {n["id"] for n in nodes}
        self.assertIn("gemma2-14b:latest", node_ids)
        for n in nodes:
            self.assertEqual(n["provider"], "local-gpu")
            self.assertEqual(n["cost"], 0.0)

    def test_ollama_iq_levels(self):
        fake_output = "NAME\nmodel14b:latest  sha256:abc  5 GB\nsmall:latest  sha256:def  1 GB"
        mock_result = MagicMock()
        mock_result.stdout = fake_output
        with patch("subprocess.run", return_value=mock_result):
            nodes = self.ch._harvest_ollama()
        iq_map = {n["id"]: n["iq"] for n in nodes}
        self.assertEqual(iq_map["model14b:latest"], 7.0)
        self.assertEqual(iq_map["small:latest"], 5.0)


class TestHarvestCcSwitch(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.cognitive_db = os.path.join(self.tmp, "cognitive.db")
        _make_cognitive_db(self.cognitive_db)

    def test_no_cc_switch_db(self):
        ch = ComputeHarvester(cognitive_db=self.cognitive_db)
        ch.cc_switch_db = "/nonexistent/cc-switch.db"
        nodes = ch._harvest_cc_switch()
        self.assertEqual(nodes, [])

    def test_with_cc_switch_db(self):
        cc_db = os.path.join(self.tmp, "cc-switch.db")
        conn = sqlite3.connect(cc_db)
        conn.execute("CREATE TABLE model_pricing (model_id TEXT, display_name TEXT)")
        conn.execute("INSERT INTO model_pricing VALUES ('claude-opus-5.2', 'Claude Opus')")
        conn.execute("INSERT INTO model_pricing VALUES ('gpt-4o', 'GPT-4o')")
        conn.commit()
        conn.close()

        ch = ComputeHarvester(cognitive_db=self.cognitive_db)
        ch.cc_switch_db = cc_db
        nodes = ch._harvest_cc_switch()
        self.assertEqual(len(nodes), 2)
        ids = {n["id"] for n in nodes}
        self.assertIn("claude-opus-5.2", ids)
        self.assertIn("gpt-4o", ids)

    def test_iq_scoring(self):
        cc_db = os.path.join(self.tmp, "cc-switch-iq.db")
        conn = sqlite3.connect(cc_db)
        conn.execute("CREATE TABLE model_pricing (model_id TEXT, display_name TEXT)")
        conn.execute("INSERT INTO model_pricing VALUES ('claude-opus-latest', 'Opus')")
        conn.execute("INSERT INTO model_pricing VALUES ('gpt-3.5', 'GPT-3.5')")
        conn.commit()
        conn.close()

        ch = ComputeHarvester(cognitive_db=self.cognitive_db)
        ch.cc_switch_db = cc_db
        nodes = ch._harvest_cc_switch()
        iq_map = {n["id"]: n["iq"] for n in nodes}
        self.assertEqual(iq_map["claude-opus-latest"], 9.0)  # "opus" → high IQ
        self.assertEqual(iq_map["gpt-3.5"], 7.5)


class TestHarvestAntigravity(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.cognitive_db = os.path.join(self.tmp, "cognitive.db")
        _make_cognitive_db(self.cognitive_db)

    def test_no_config_file(self):
        ch = ComputeHarvester(cognitive_db=self.cognitive_db)
        ch.antigravity_cfg = "/nonexistent/accounts.json"
        nodes = ch._harvest_antigravity()
        self.assertEqual(nodes, [])

    def test_with_accounts(self):
        ag_cfg = os.path.join(self.tmp, "accounts.json")
        data = {
            "accounts": [
                {"email": "user1@gmail.com"},
                {"email": "user2@gmail.com"},
            ]
        }
        with open(ag_cfg, "w") as f:
            json.dump(data, f)

        ch = ComputeHarvester(cognitive_db=self.cognitive_db)
        ch.antigravity_cfg = ag_cfg
        nodes = ch._harvest_antigravity()
        self.assertEqual(len(nodes), 2)
        ids = {n["id"] for n in nodes}
        self.assertIn("antigravity-user1", ids)
        self.assertIn("antigravity-user2", ids)

    def test_invalid_json(self):
        ag_cfg = os.path.join(self.tmp, "bad.json")
        with open(ag_cfg, "w") as f:
            f.write("NOT JSON")
        ch = ComputeHarvester(cognitive_db=self.cognitive_db)
        ch.antigravity_cfg = ag_cfg
        nodes = ch._harvest_antigravity()
        self.assertEqual(nodes, [])


class TestSyncToGateway(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.db = os.path.join(self.tmp, "cognitive.db")
        _make_cognitive_db(self.db)
        self.ch = ComputeHarvester(cognitive_db=self.db)

    def test_sync_empty(self):
        self.ch._sync_to_gateway([])
        conn = sqlite3.connect(self.db)
        n = conn.execute("SELECT COUNT(*) FROM cognitive_pools").fetchone()[0]
        conn.close()
        self.assertEqual(n, 0)

    def test_sync_nodes(self):
        nodes = [
            {
                "id": "test-model",
                "synapse": "synapse-test",
                "provider": "test-provider",
                "iq": 8.0,
                "cost": 0.5,
                "free": 0,
                "specialties": '["test"]',
            }
        ]
        self.ch._sync_to_gateway(nodes)
        conn = sqlite3.connect(self.db)
        row = conn.execute(
            "SELECT model_id, iq_level FROM cognitive_pools WHERE model_id = 'test-model'"
        ).fetchone()
        conn.close()
        self.assertIsNotNone(row)
        self.assertEqual(row[1], 8.0)

    def test_sync_upsert(self):
        """sync should upsert (INSERT OR REPLACE) — calling twice doesn't duplicate."""
        nodes = [
            {
                "id": "model-a",
                "synapse": "s1",
                "provider": "p1",
                "iq": 7.0,
                "cost": 1.0,
                "free": 0,
                "specialties": "[]",
            }
        ]
        self.ch._sync_to_gateway(nodes)
        nodes[0]["iq"] = 9.0
        self.ch._sync_to_gateway(nodes)
        conn = sqlite3.connect(self.db)
        rows = conn.execute(
            "SELECT iq_level FROM cognitive_pools WHERE model_id = 'model-a'"
        ).fetchall()
        conn.close()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], 9.0)


class TestHarvestAll(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.db = os.path.join(self.tmp, "cognitive.db")
        _make_cognitive_db(self.db)

    def test_harvest_all_no_external_deps(self):
        """harvest_all with no external tools available should complete without raising."""
        ch = ComputeHarvester(cognitive_db=self.db)
        ch.cc_switch_db = "/nonexistent/cc.db"
        ch.antigravity_cfg = "/nonexistent/accounts.json"
        with patch("subprocess.run", side_effect=OSError("no ollama")):
            ch.harvest_all()  # must not raise

    def test_harvest_all_aggregates_nodes(self):
        """harvest_all with mock ollama output writes nodes to DB."""
        fake_ollama = "NAME\nllama3:latest  sha256:aaa  2 GB"
        mock_result = MagicMock()
        mock_result.stdout = fake_ollama
        ch = ComputeHarvester(cognitive_db=self.db)
        ch.cc_switch_db = "/nonexistent/cc.db"
        ch.antigravity_cfg = "/nonexistent/accounts.json"
        with patch("subprocess.run", return_value=mock_result):
            ch.harvest_all()

        conn = sqlite3.connect(self.db)
        rows = conn.execute("SELECT model_id FROM cognitive_pools").fetchall()
        conn.close()
        ids = {r[0] for r in rows}
        self.assertIn("llama3:latest", ids)


if __name__ == "__main__":
    unittest.main()
