# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""场景二单元测试。"""
from __future__ import annotations

import importlib
import json
import sqlite3
import sys
import tempfile
from pathlib import Path

import pytest

# Add project root to sys.path for imports
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))


@pytest.fixture
def empty_db():
    """创建空的临时 FactGraph 数据库。"""
    fd, path = tempfile.mkstemp(suffix=".db")
    conn = sqlite3.connect(path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS fact_triples (
            id TEXT PRIMARY KEY,
            sub TEXT NOT NULL,
            pred TEXT NOT NULL,
            obj TEXT NOT NULL,
            metadata TEXT DEFAULT '{}',
            source_node_id TEXT DEFAULT 'local_prime',
            timestamp TEXT DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()
    yield path
    Path(path).unlink()


class TestConflictDetection:
    def setup_method(self):
        self.detect = importlib.import_module("workflows.scenario2.detect_conflicts")

    def test_no_conflicts_empty_db(self, empty_db):
        conn = sqlite3.connect(empty_db)
        conn.row_factory = sqlite3.Row
        assert len(self.detect.get_conflict_via_definitions(conn)) == 0
        assert len(self.detect.get_all_conflicts(conn)) == 0
        conn.close()

    def test_detect_known_conflicts(self, empty_db):
        conn = sqlite3.connect(empty_db)
        conn.row_factory = sqlite3.Row
        meta = json.dumps({"source": "test", "confidence": 0.8})
        conn.execute(
            "INSERT INTO fact_triples (id, sub, pred, obj, metadata, source_node_id) VALUES (?,?,?,?,?,?)",
            ("1", "Rust", "use_case", "系统编程", meta, "scenario2"),
        )
        conn.execute(
            "INSERT INTO fact_triples (id, sub, pred, obj, metadata, source_node_id) VALUES (?,?,?,?,?,?)",
            ("2", "Rust", "use_case", "WebAssembly", meta, "scenario2"),
        )
        conn.commit()
        conflicts = self.detect.get_conflict_via_definitions(conn)
        assert len(conflicts) == 1
        assert conflicts[0]["sub"] == "Rust"
        assert conflicts[0]["unique_statements"] == 2
        conn.close()

    def test_generate_report(self):
        conflicts = [{
            "sub": "Rust", "pred": "use_case", "fact_count": 2, "unique_statements": 2,
            "facts": [
                {"obj": "系统编程", "source": "test_a", "confidence": 0.8},
                {"obj": "WebAssembly", "source": "test_b", "confidence": 0.6},
            ],
        }]
        report = self.detect.generate_report(conflicts)
        assert "Rust" in report
        assert "系统编程" in report


class TestDeterministicCouncil:
    def setup_method(self):
        self.council = importlib.import_module("workflows.scenario2.run_council_deliberation")

    def test_weighted_resolution(self):
        conflict = {
            "sub": "Rust", "pred": "use_case",
            "facts": [
                {"obj": "系统编程", "source": "notes", "confidence": 0.9},
                {"obj": "WebAssembly", "source": "chat", "confidence": 0.6},
            ],
        }
        result = self.council.run_deterministic_council(conflict)
        assert result["method"] == "deterministic_fallback"
        assert "断言1" in result["weights"]
        assert result["weights"]["断言1"] > result["weights"]["断言2"]


class TestWeightedMerge:
    def setup_method(self):
        self.merge = importlib.import_module("workflows.scenario2.apply_weighted_merge")

    def test_apply_weights(self, empty_db):
        conn = sqlite3.connect(empty_db)
        meta = json.dumps({"source": "test", "confidence": 0.8})
        conn.execute(
            "INSERT INTO fact_triples (id, sub, pred, obj, metadata, source_node_id) VALUES (?,?,?,?,?,?)",
            ("1", "Rust", "use_case", "系统编程", meta, "scenario2"),
        )
        conn.execute(
            "INSERT INTO fact_triples (id, sub, pred, obj, metadata, source_node_id) VALUES (?,?,?,?,?,?)",
            ("2", "Rust", "use_case", "WebAssembly", meta, "scenario2"),
        )
        conn.commit()
        conn.close()

        results = self.merge.load_and_weight(db_path=empty_db)
        conn = sqlite3.connect(empty_db)
        stats = self.merge.apply_weights(conn, results)
        assert stats["updated"] >= 2
        conn.close()

        conn = sqlite3.connect(empty_db)
        cursor = conn.cursor()
        cursor.execute("SELECT metadata FROM fact_triples WHERE id='1'")
        updated_meta = json.loads(cursor.fetchone()[0])
        assert "council_weight" in updated_meta
        assert updated_meta["council_resolved"] is True
        conn.close()


class TestRecallVerification:
    def setup_method(self):
        self.recall = importlib.import_module("workflows.scenario2.recall_verification")

    def test_query_knowledge(self, empty_db):
        conn = sqlite3.connect(empty_db)
        meta = json.dumps({"source": "test", "confidence": 0.8})
        conn.execute("INSERT INTO fact_triples (id, sub, pred, obj, metadata) VALUES (?,?,?,?,?)",
                     ("1", "Rust知识", "学习", "开始学习Rust所有权", meta))
        conn.commit()
        results = self.recall.query_knowledge(conn, "Rust")
        assert len(results) >= 1
        assert results[0]["source"] == "test"
        conn.close()
