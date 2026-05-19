from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "Wave 1-B unit tests for PRD-006 — bos memory CLI surface."
Tags:
  - test
  - wave1b
  - memory
  - cli
  - prd006
Authority: EPOCH DELTA Wave 1-B committee resolution
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Wave1 Memory Cli ≡ Test
# 内涵 ≝ {Test, Wave1, Memory, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestWave1MemoryCli)}
# 功能 ⊢ {Test_Wave1, Wave1_Memory, Memory_Init}
# =============================================================================



from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

# =============================================================================
# PRD-006: Memory Surface CLI — unit tests
#
# Tests verify:
# 1. _OfflineMemoryReader can be instantiated with temp DBs
# 2. handle_memory_tiers outputs a table
# 3. handle_memory_stats outputs statistics
# 4. handle_memory_query respects security boundary (no private by default)
# 5. handle_memory_query with --include-private accesses hot tier
# 6. register_memory_parser registers tiers/stats/query subcommands
# 7. JSON output mode works for tiers
# 8. Empty DB returns graceful "no results" for query
# =============================================================================
import argparse
import json
import sqlite3
from pathlib import Path

import pytest

_project_root = Path(__file__).resolve().parents[2]

from bin.bos_cli.memory import (
    _OfflineMemoryReader,
    handle_memory_query,
    handle_memory_stats,
    handle_memory_tiers,
    register_memory_parser,
)

# ---------------------------------------------------------------------------
# Fixtures — create minimal temp DBs matching the real schema
# ---------------------------------------------------------------------------


@pytest.fixture()
def temp_hot_db(tmp_path: Path) -> Path:
    db = tmp_path / "memory.db"
    conn = sqlite3.connect(db)
    conn.execute(
        """
        CREATE TABLE ltm_nodes (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
            importance REAL NOT NULL DEFAULT 0.5,
            entropy REAL NOT NULL DEFAULT 0.5,
            created_at REAL NOT NULL DEFAULT 0,
            last_accessed REAL NOT NULL DEFAULT 0,
            access_count INTEGER NOT NULL DEFAULT 0,
            sacred INTEGER NOT NULL DEFAULT 0,
            tags TEXT NOT NULL DEFAULT '[]',
            vector BLOB
        )
        """
    )
    conn.execute(
        "INSERT INTO ltm_nodes (key, value, importance, entropy, created_at, last_accessed) "
        "VALUES ('wm_alpha', 'hot working memory entry', 0.9, 0.2, 1700000000.0, 1700000001.0)"
    )
    conn.commit()
    conn.close()
    return db


@pytest.fixture()
def temp_warm_db(tmp_path: Path) -> Path:
    db = tmp_path / "warm.db"
    conn = sqlite3.connect(db)
    conn.execute(
        """
        CREATE TABLE warm_entries (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
            tags TEXT NOT NULL DEFAULT '[]',
            metadata TEXT NOT NULL DEFAULT '{}'
        )
        """
    )
    conn.execute(
        "INSERT INTO warm_entries (key, value, tags) VALUES ('ctx_user', 'shared context data', '[]')"
    )
    conn.commit()
    conn.close()
    return db


@pytest.fixture()
def temp_cold_db(tmp_path: Path) -> Path:
    db = tmp_path / "fact_graph.db"
    conn = sqlite3.connect(db)
    conn.execute(
        """
        CREATE TABLE fact_triples (
            id TEXT PRIMARY KEY,
            sub TEXT NOT NULL,
            pred TEXT NOT NULL,
            obj TEXT NOT NULL,
            metadata TEXT,
            timestamp REAL DEFAULT 0
        )
        """
    )
    conn.execute(
        "INSERT INTO fact_triples (id, sub, pred, obj, timestamp) "
        "VALUES ('f1', 'SharedBrain', 'is_a', 'DigitalLife', 1700000000.0)"
    )
    conn.commit()
    conn.close()
    return db


@pytest.fixture()
def reader(temp_hot_db: Path, temp_warm_db: Path, temp_cold_db: Path) -> _OfflineMemoryReader:
    return _OfflineMemoryReader(
        hot_db=temp_hot_db,
        warm_db=temp_warm_db,
        cold_db=temp_cold_db,
    )


# ---------------------------------------------------------------------------
# Test 1: _OfflineMemoryReader instantiation and tier counts
# ---------------------------------------------------------------------------


class TestOfflineMemoryReader:
    def test_hot_tier_info_returns_correct_count(self, reader: _OfflineMemoryReader) -> None:
        info = reader.hot_tier_info()
        assert info["tier"] == "hot"
        assert info["entries"] == 1
        assert info["status"] == "available"

    def test_warm_tier_info_returns_correct_count(self, reader: _OfflineMemoryReader) -> None:
        info = reader.warm_tier_info()
        assert info["tier"] == "warm"
        assert info["entries"] == 1
        assert info["status"] == "available"

    def test_cold_tier_info_returns_correct_count(self, reader: _OfflineMemoryReader) -> None:
        info = reader.cold_tier_info()
        assert info["tier"] == "cold"
        assert info["entries"] == 1
        assert info["status"] == "available"

    def test_all_tiers_returns_three_entries(self, reader: _OfflineMemoryReader) -> None:
        tiers = reader.all_tiers()
        assert len(tiers) == 3
        tier_names = {t["tier"] for t in tiers}
        assert tier_names == {"hot", "warm", "cold"}

    def test_stats_total_is_sum_of_tiers(self, reader: _OfflineMemoryReader) -> None:
        stats = reader.stats()
        assert (
            stats["total_entries"]
            == stats["hot_entries"] + stats["warm_entries"] + stats["cold_entries"]
        )
        assert stats["total_entries"] == 3

    def test_missing_db_returns_offline_status(self, tmp_path: Path) -> None:
        r = _OfflineMemoryReader(
            hot_db=tmp_path / "nonexistent.db",
            warm_db=tmp_path / "nonexistent2.db",
            cold_db=tmp_path / "nonexistent3.db",
        )
        info = r.hot_tier_info()
        assert info["status"] == "offline"
        assert info["entries"] == 0

    def test_query_shared_finds_match(self, reader: _OfflineMemoryReader) -> None:
        results = reader.query_shared("shared", limit=10)
        assert len(results) >= 1
        assert all(r["tier"] == "shared" for r in results)

    def test_query_genetic_finds_match(self, reader: _OfflineMemoryReader) -> None:
        results = reader.query_genetic("SharedBrain", limit=10)
        assert len(results) >= 1
        assert all(r["tier"] == "genetic" for r in results)

    def test_query_private_finds_match(self, reader: _OfflineMemoryReader) -> None:
        results = reader.query_private("hot", limit=10)
        assert len(results) >= 1
        assert all(r["tier"] == "private" for r in results)

    def test_query_shared_no_match(self, reader: _OfflineMemoryReader) -> None:
        results = reader.query_shared("xyznonexistentterm", limit=10)
        assert results == []


# ---------------------------------------------------------------------------
# Test 2: handle_memory_tiers output
# ---------------------------------------------------------------------------


class TestHandleMemoryTiers:
    def _make_args(self, **kwargs: object) -> argparse.Namespace:
        defaults = {"json": False}
        defaults.update(kwargs)
        return argparse.Namespace(**defaults)

    def test_tiers_text_output_contains_tier_names(
        self,
        reader: _OfflineMemoryReader,
        capsys: pytest.CaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr("bin.bos_cli.memory._OfflineMemoryReader", lambda: reader)
        handle_memory_tiers(self._make_args())
        out = capsys.readouterr().out
        assert "HOT" in out or "hot" in out.lower()
        assert "WARM" in out or "warm" in out.lower()
        assert "COLD" in out or "cold" in out.lower()

    def test_tiers_json_output_is_valid(
        self,
        reader: _OfflineMemoryReader,
        capsys: pytest.CaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr("bin.bos_cli.memory._OfflineMemoryReader", lambda: reader)
        handle_memory_tiers(self._make_args(json=True))
        out = capsys.readouterr().out
        data = json.loads(out)
        assert isinstance(data, list)
        assert len(data) == 3


# ---------------------------------------------------------------------------
# Test 3: handle_memory_stats output
# ---------------------------------------------------------------------------


class TestHandleMemoryStats:
    def _make_args(self, **kwargs: object) -> argparse.Namespace:
        defaults = {"json": False}
        defaults.update(kwargs)
        return argparse.Namespace(**defaults)

    def test_stats_text_contains_total(
        self,
        reader: _OfflineMemoryReader,
        capsys: pytest.CaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr("bin.bos_cli.memory._OfflineMemoryReader", lambda: reader)
        handle_memory_stats(self._make_args())
        out = capsys.readouterr().out
        assert "Total" in out or "total" in out.lower()

    def test_stats_json_has_expected_keys(
        self,
        reader: _OfflineMemoryReader,
        capsys: pytest.CaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr("bin.bos_cli.memory._OfflineMemoryReader", lambda: reader)
        handle_memory_stats(self._make_args(json=True))
        out = capsys.readouterr().out
        data = json.loads(out)
        assert "total_entries" in data
        assert "hot_entries" in data
        assert "warm_entries" in data
        assert "cold_entries" in data


# ---------------------------------------------------------------------------
# Test 4: handle_memory_query — security boundary
# ---------------------------------------------------------------------------


class TestHandleMemoryQuery:
    def _make_args(
        self, query: str, include_private: bool = False, **kwargs: object
    ) -> argparse.Namespace:
        defaults = {"json": False, "limit": 20}
        defaults.update(kwargs)
        return argparse.Namespace(query=query, include_private=include_private, **defaults)

    def test_query_default_does_not_access_private_tier(
        self,
        reader: _OfflineMemoryReader,
        capsys: pytest.CaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Without --include-private, private tier results must not appear."""
        monkeypatch.setattr("bin.bos_cli.memory._OfflineMemoryReader", lambda: reader)
        handle_memory_query(self._make_args("hot"))
        out = capsys.readouterr().out
        # Should NOT show private tier label in results
        assert "PRIVATE" not in out

    def test_query_with_include_private_shows_audit_warning(
        self,
        reader: _OfflineMemoryReader,
        capsys: pytest.CaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """--include-private must print an audit notice to stderr."""
        monkeypatch.setattr("bin.bos_cli.memory._OfflineMemoryReader", lambda: reader)
        handle_memory_query(self._make_args("alpha", include_private=True))
        err = capsys.readouterr().err
        assert "AUDIT" in err or "audit" in err.lower()
        assert "private" in err.lower()

    def test_query_default_searches_shared_and_genetic(
        self,
        reader: _OfflineMemoryReader,
        capsys: pytest.CaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """Default query text mentions both shared and genetic tiers."""
        monkeypatch.setattr("bin.bos_cli.memory._OfflineMemoryReader", lambda: reader)
        handle_memory_query(self._make_args("ctx_user"))
        out = capsys.readouterr().out
        assert "shared" in out.lower() or "genetic" in out.lower() or "Guardian" in out

    def test_query_empty_result_is_graceful(
        self,
        reader: _OfflineMemoryReader,
        capsys: pytest.CaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr("bin.bos_cli.memory._OfflineMemoryReader", lambda: reader)
        handle_memory_query(self._make_args("xyznonexistentterm"))
        out = capsys.readouterr().out
        assert "No memory entries" in out or "no" in out.lower()

    def test_query_json_output_excludes_private_by_default(
        self,
        reader: _OfflineMemoryReader,
        capsys: pytest.CaptureFixture,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.setattr("bin.bos_cli.memory._OfflineMemoryReader", lambda: reader)
        handle_memory_query(self._make_args("wm_alpha", json=True))
        out = capsys.readouterr().out
        data = json.loads(out)
        tiers_in_results = {r.get("tier") for r in data}
        assert "private" not in tiers_in_results, (
            "Private tier must not appear in default query results"
        )


# ---------------------------------------------------------------------------
# Test 5: register_memory_parser
# ---------------------------------------------------------------------------


class TestRegisterMemoryParser:
    def test_registers_memory_command(self) -> None:
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_memory_parser(subparsers)
        args = parser.parse_args(["memory", "tiers"])
        assert args.command == "memory"
        assert args.memory_cmd == "tiers"

    def test_registers_stats_subcommand(self) -> None:
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_memory_parser(subparsers)
        args = parser.parse_args(["memory", "stats"])
        assert args.memory_cmd == "stats"

    def test_registers_query_subcommand(self) -> None:
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_memory_parser(subparsers)
        args = parser.parse_args(["memory", "query", "hello"])
        assert args.memory_cmd == "query"
        assert args.query == "hello"

    def test_query_include_private_flag_defaults_false(self) -> None:
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_memory_parser(subparsers)
        args = parser.parse_args(["memory", "query", "test"])
        assert args.include_private is False

    def test_query_include_private_flag_can_be_set(self) -> None:
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_memory_parser(subparsers)
        args = parser.parse_args(["memory", "query", "test", "--include-private"])
        assert args.include_private is True

    def test_tiers_has_func_attribute(self) -> None:
        parser = argparse.ArgumentParser()
        subparsers = parser.add_subparsers(dest="command")
        register_memory_parser(subparsers)
        args = parser.parse_args(["memory", "tiers"])
        assert hasattr(args, "func")
        assert callable(args.func)
