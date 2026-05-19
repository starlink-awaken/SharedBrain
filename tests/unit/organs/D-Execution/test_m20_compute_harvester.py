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
# Test M20 Compute Harvester ≡ Test
# 内涵 ≝ {Test, M20, Compute, Harvester}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestM20ComputeHarvester)}
# 功能 ⊢ {Test_M20, M20_Compute, Compute_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

"""
Targeted unit tests for organs/D-Execution/organs/engine/compute_harvester.py

Covers (supplemental to existing test_compute_harvester_coverage.py):
- Harvester initialisation with default and custom paths
- _harvest_ollama() happy-path multi-model parse
- _harvest_ollama() with subprocess OSError (graceful empty list)
- _harvest_ollama() with empty stdout (no crash)
- _harvest_cc_switch() when db file absent returns []
- _harvest_antigravity() when config absent returns []
- _harvest_antigravity() with valid JSON multi-account
- _harvest_trae() with no binaries present returns []
- _sync_to_gateway() with multiple nodes writes all rows
- harvest_all() calls sync once and consolidates results
"""

import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
ROOT = Path(__file__).resolve().parents[4]

from organs.D_Execution.organs.engine.compute_harvester import ComputeHarvester

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_cognitive_db(path: str) -> None:
    """Create the minimal cognitive_pools table required by _sync_to_gateway."""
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


def _harvester(cognitive_db: str) -> ComputeHarvester:
    ch = ComputeHarvester.__new__(ComputeHarvester)
    ch.cognitive_db = cognitive_db
    ch.cc_switch_db = "/nonexistent/cc-switch.db"
    ch.antigravity_cfg = "/nonexistent/accounts.json"
    return ch


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestComputeHarvesterInit(unittest.TestCase):
    def test_default_init_sets_cognitive_db(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db = os.path.join(td, "cognitive.db")
            _make_cognitive_db(db)
            ch = ComputeHarvester(cognitive_db=db)
            self.assertEqual(ch.cognitive_db, db)

    def test_cc_switch_db_from_env(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db = os.path.join(td, "cognitive.db")
            _make_cognitive_db(db)
            custom_path = "/tmp/test-cc-switch.db"
            with patch.dict(os.environ, {"BOS_CC_SWITCH_DB": custom_path}):
                ch = ComputeHarvester(cognitive_db=db)
                self.assertEqual(ch.cc_switch_db, custom_path)

    def test_antigravity_cfg_from_env(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db = os.path.join(td, "cognitive.db")
            _make_cognitive_db(db)
            custom_path = "/tmp/test-accounts.json"
            with patch.dict(os.environ, {"BOS_ANTIGRAVITY_CFG": custom_path}):
                ch = ComputeHarvester(cognitive_db=db)
                self.assertEqual(ch.antigravity_cfg, custom_path)


class TestHarvestOllama(unittest.TestCase):
    def setUp(self) -> None:
        self.td = tempfile.TemporaryDirectory()
        db = os.path.join(self.td.name, "cognitive.db")
        _make_cognitive_db(db)
        self.ch = _harvester(db)

    def tearDown(self) -> None:
        self.td.cleanup()

    def _mock_run(self, stdout: str):
        result = MagicMock()
        result.stdout = stdout
        result.returncode = 0
        return result

    def test_harvest_ollama_parses_model_names(self) -> None:
        stdout = "NAME\nllama3:14b  abc  def\ngemma3:2b  xyz  uvw\n"
        with patch("subprocess.run", return_value=self._mock_run(stdout)):
            nodes = self.ch._harvest_ollama()
        self.assertEqual(len(nodes), 2)
        ids = [n["id"] for n in nodes]
        self.assertIn("llama3:14b", ids)
        self.assertIn("gemma3:2b", ids)

    def test_harvest_ollama_14b_model_iq_7(self) -> None:
        stdout = "NAME\nllama3:14b  xxx  yyy\n"
        with patch("subprocess.run", return_value=self._mock_run(stdout)):
            nodes = self.ch._harvest_ollama()
        self.assertEqual(nodes[0]["iq"], 7.0)

    def test_harvest_ollama_small_model_iq_5(self) -> None:
        stdout = "NAME\ngemma:2b  xxx  yyy\n"
        with patch("subprocess.run", return_value=self._mock_run(stdout)):
            nodes = self.ch._harvest_ollama()
        self.assertEqual(nodes[0]["iq"], 5.0)

    def test_harvest_ollama_os_error_returns_empty_list(self) -> None:
        with patch("subprocess.run", side_effect=OSError("ollama not found")):
            nodes = self.ch._harvest_ollama()
        self.assertEqual(nodes, [])

    def test_harvest_ollama_empty_stdout_returns_empty_list(self) -> None:
        with patch("subprocess.run", return_value=self._mock_run("NAME\n")):
            nodes = self.ch._harvest_ollama()
        self.assertEqual(nodes, [])

    def test_harvest_ollama_nodes_have_required_keys(self) -> None:
        stdout = "NAME\ndeepseek:7b  v1  tag\n"
        with patch("subprocess.run", return_value=self._mock_run(stdout)):
            nodes = self.ch._harvest_ollama()
        for key in ("id", "synapse", "provider", "iq", "cost", "free", "specialties"):
            self.assertIn(key, nodes[0])


class TestHarvestCcSwitchAbsent(unittest.TestCase):
    def setUp(self) -> None:
        self.td = tempfile.TemporaryDirectory()
        db = os.path.join(self.td.name, "cognitive.db")
        _make_cognitive_db(db)
        self.ch = _harvester(db)

    def tearDown(self) -> None:
        self.td.cleanup()

    def test_harvest_cc_switch_absent_returns_empty(self) -> None:
        nodes = self.ch._harvest_cc_switch()
        self.assertEqual(nodes, [])


class TestHarvestAntigravity(unittest.TestCase):
    def setUp(self) -> None:
        self.td = tempfile.TemporaryDirectory()
        db = os.path.join(self.td.name, "cognitive.db")
        _make_cognitive_db(db)
        self.ch = _harvester(db)

    def tearDown(self) -> None:
        self.td.cleanup()

    def test_harvest_antigravity_absent_returns_empty(self) -> None:
        nodes = self.ch._harvest_antigravity()
        self.assertEqual(nodes, [])

    def test_harvest_antigravity_multi_account(self) -> None:
        cfg = {
            "accounts": [
                {"email": "alice@example.com"},
                {"email": "bob@example.com"},
            ]
        }
        cfg_path = os.path.join(self.td.name, "accounts.json")
        with open(cfg_path, "w") as f:
            json.dump(cfg, f)
        self.ch.antigravity_cfg = cfg_path
        nodes = self.ch._harvest_antigravity()
        self.assertEqual(len(nodes), 2)
        ids = [n["id"] for n in nodes]
        self.assertIn("antigravity-alice", ids)
        self.assertIn("antigravity-bob", ids)

    def test_harvest_antigravity_nodes_are_free(self) -> None:
        cfg = {"accounts": [{"email": "user@example.com"}]}
        cfg_path = os.path.join(self.td.name, "accounts.json")
        with open(cfg_path, "w") as f:
            json.dump(cfg, f)
        self.ch.antigravity_cfg = cfg_path
        nodes = self.ch._harvest_antigravity()
        self.assertEqual(nodes[0]["free"], 1)
        self.assertEqual(nodes[0]["cost"], 0.0)


class TestHarvestTrae(unittest.TestCase):
    def setUp(self) -> None:
        self.td = tempfile.TemporaryDirectory()
        db = os.path.join(self.td.name, "cognitive.db")
        _make_cognitive_db(db)
        self.ch = _harvester(db)

    def tearDown(self) -> None:
        self.td.cleanup()

    def test_harvest_trae_no_binaries_returns_empty(self) -> None:
        with patch("os.path.exists", return_value=False):
            nodes = self.ch._harvest_trae()
        self.assertEqual(nodes, [])


class TestSyncToGateway(unittest.TestCase):
    def setUp(self) -> None:
        self.td = tempfile.TemporaryDirectory()
        self.db = os.path.join(self.td.name, "cognitive.db")
        _make_cognitive_db(self.db)
        self.ch = _harvester(self.db)

    def tearDown(self) -> None:
        self.td.cleanup()

    def _sample_nodes(self, count: int = 3) -> list[dict]:
        return [
            {
                "id": f"model-{i}",
                "synapse": "synapse-test",
                "provider": "local",
                "iq": 8.0,
                "cost": 0.0,
                "free": 1,
                "specialties": '["test"]',
            }
            for i in range(count)
        ]

    def test_sync_writes_all_nodes(self) -> None:
        nodes = self._sample_nodes(3)
        self.ch._sync_to_gateway(nodes)
        conn = sqlite3.connect(self.db)
        count = conn.execute("SELECT COUNT(*) FROM cognitive_pools").fetchone()[0]
        conn.close()
        self.assertEqual(count, 3)

    def test_sync_upserts_on_duplicate_id(self) -> None:
        nodes = self._sample_nodes(1)
        self.ch._sync_to_gateway(nodes)
        # Update IQ and sync again
        nodes[0]["iq"] = 9.9
        self.ch._sync_to_gateway(nodes)
        conn = sqlite3.connect(self.db)
        row = conn.execute(
            "SELECT iq_level FROM cognitive_pools WHERE model_id = ?", (nodes[0]["id"],)
        ).fetchone()
        conn.close()
        self.assertAlmostEqual(row[0], 9.9, places=3)

    def test_harvest_all_calls_sync_once(self) -> None:
        with (
            patch.object(self.ch, "_harvest_ollama", return_value=[]),
            patch.object(self.ch, "_harvest_cc_switch", return_value=[]),
            patch.object(self.ch, "_harvest_antigravity", return_value=[]),
            patch.object(self.ch, "_harvest_trae", return_value=[]),
            patch.object(self.ch, "_sync_to_gateway") as mock_sync,
        ):
            self.ch.harvest_all()
        mock_sync.assert_called_once()


if __name__ == "__main__":
    unittest.main()
