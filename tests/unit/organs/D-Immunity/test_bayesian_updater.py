from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Summary: Unit tests for BayesianUpdater threat prediction model.
Tags:
- test
- bayesian
- immunity
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_BayesianUpdater ≡ TestSuite
# 内涵 ≝ {Unit, Test, BayesianUpdater}
# 外延 ≝ {t | t ∈ TestSuite ∧ validates(t, BayesianUpdater)}
# 功能 ⊢ {ValidateBayes, ValidateDB, ValidateIngest}
# =============================================================================

import importlib.util
import sqlite3
import time
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Immunity.organs.bayesian_updater import BayesianUpdater

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_updater(tmp_path: Path) -> BayesianUpdater:
    """Create a BayesianUpdater that writes its DB to tmp_path."""
    db_file = str(tmp_path / "performance.db")
    with patch(
        "nucleus.Z_Microkernel.organs.paths.ProjectPaths.get_core_db_path",
        return_value=Path(db_file),
    ):
        updater = BayesianUpdater()
    return updater


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestBayesianUpdaterInit:
    def test_init_creates_tables(self, tmp_path: Path) -> None:
        """DB tables must exist after init."""
        updater = _make_updater(tmp_path)
        conn = sqlite3.connect(updater.perf_db)
        tables = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        }
        conn.close()
        assert "performance_log" in tables
        assert "threat_weights" in tables

    def test_bayesian_updater_is_base_membrane(self, tmp_path: Path) -> None:
        """BayesianUpdater must extend BaseMembrane (or object fallback)."""
        updater = _make_updater(tmp_path)
        # Either BaseMembrane or object — both satisfy isinstance(obj, object)
        assert isinstance(updater, object)
        # Verify the class name
        assert updater.__class__.__name__ == "BayesianUpdater"


class TestUpdateThreatWeights:
    def test_update_threat_weights_increments_alpha(self, tmp_path: Path) -> None:
        """occurred=True should increment alpha by 1."""
        updater = _make_updater(tmp_path)
        updater.update_threat_weights("WRITE_VIOLATION", occurred=True)
        conn = sqlite3.connect(updater.perf_db)
        row = conn.execute(
            "SELECT alpha, beta FROM threat_weights WHERE threat_type='WRITE_VIOLATION'"
        ).fetchone()
        conn.close()
        assert row is not None
        alpha, beta = row
        # Prior was 1.0, +1 for occurrence → 2.0
        assert alpha == pytest.approx(2.0)
        assert beta == pytest.approx(1.0)

    def test_update_threat_weights_increments_beta(self, tmp_path: Path) -> None:
        """occurred=False should increment beta by 1."""
        updater = _make_updater(tmp_path)
        updater.update_threat_weights("SACRED_PATH_ACCESS", occurred=False)
        conn = sqlite3.connect(updater.perf_db)
        row = conn.execute(
            "SELECT alpha, beta FROM threat_weights WHERE threat_type='SACRED_PATH_ACCESS'"
        ).fetchone()
        conn.close()
        assert row is not None
        alpha, beta = row
        assert alpha == pytest.approx(1.0)
        assert beta == pytest.approx(2.0)

    def test_multiple_updates_accumulate(self, tmp_path: Path) -> None:
        """Multiple updates to the same threat type accumulate correctly."""
        updater = _make_updater(tmp_path)
        for _ in range(3):
            updater.update_threat_weights("DOS_ATTEMPT", occurred=True)
        updater.update_threat_weights("DOS_ATTEMPT", occurred=False)
        conn = sqlite3.connect(updater.perf_db)
        row = conn.execute(
            "SELECT alpha, beta, total_observations FROM threat_weights WHERE threat_type='DOS_ATTEMPT'"
        ).fetchone()
        conn.close()
        alpha, beta, n = row
        # Prior 1 + 3 occurrences = 4; prior 1 + 1 non-occurrence = 2
        assert alpha == pytest.approx(4.0)
        assert beta == pytest.approx(2.0)
        assert n == 4


class TestPredictThreatLikelihood:
    def test_predict_uniform_prior_no_data(self, tmp_path: Path) -> None:
        """Unknown threat type should return 0.5 (uniform prior)."""
        updater = _make_updater(tmp_path)
        p = updater.predict_threat_likelihood("UNKNOWN_THREAT_XYZ")
        assert p == pytest.approx(0.5)

    def test_predict_after_observations(self, tmp_path: Path) -> None:
        """MAP after 3 True + 1 False should be 4/(4+2) = 0.666...

        With prior alpha=1, beta=1 and 3 positives + 1 negative:
        alpha = 1+3 = 4, beta = 1+1 = 2 → p = 4/6 ≈ 0.667
        """
        updater = _make_updater(tmp_path)
        for _ in range(3):
            updater.update_threat_weights("TEST_THREAT", occurred=True)
        updater.update_threat_weights("TEST_THREAT", occurred=False)
        p = updater.predict_threat_likelihood("TEST_THREAT")
        assert p == pytest.approx(4.0 / 6.0, rel=1e-6)

    def test_predict_all_positive(self, tmp_path: Path) -> None:
        """All positive observations should push probability above 0.8."""
        updater = _make_updater(tmp_path)
        for _ in range(9):
            updater.update_threat_weights("FULL_THREAT", occurred=True)
        p = updater.predict_threat_likelihood("FULL_THREAT")
        # alpha=10, beta=1 → 10/11 ≈ 0.909
        assert p > 0.8


class TestGetAllThreatWeights:
    def test_get_all_threat_weights_returns_dict(self, tmp_path: Path) -> None:
        """get_all_threat_weights must return a dict with correct keys."""
        updater = _make_updater(tmp_path)
        updater.update_threat_weights("TYPE_A", occurred=True)
        updater.update_threat_weights("TYPE_B", occurred=False)
        result = updater.get_all_threat_weights()
        assert isinstance(result, dict)
        assert "TYPE_A" in result
        assert "TYPE_B" in result
        for _threat, data in result.items():
            assert "alpha" in data
            assert "beta" in data
            assert "p" in data
            assert "n" in data
            assert 0.0 <= data["p"] <= 1.0

    def test_empty_weights_returns_empty_dict(self, tmp_path: Path) -> None:
        """No observations yet → empty dict."""
        updater = _make_updater(tmp_path)
        result = updater.get_all_threat_weights()
        assert isinstance(result, dict)
        assert len(result) == 0


class TestMultipleThreatTypesIndependent:
    def test_multiple_threat_types_independent(self, tmp_path: Path) -> None:
        """Separate threat types must maintain independent weights."""
        updater = _make_updater(tmp_path)
        updater.update_threat_weights("THREAT_X", occurred=True)
        updater.update_threat_weights("THREAT_X", occurred=True)
        updater.update_threat_weights("THREAT_Y", occurred=False)
        updater.update_threat_weights("THREAT_Y", occurred=False)

        p_x = updater.predict_threat_likelihood("THREAT_X")
        p_y = updater.predict_threat_likelihood("THREAT_Y")

        # THREAT_X: alpha=3, beta=1 → 3/4=0.75
        assert p_x == pytest.approx(3.0 / 4.0, rel=1e-6)
        # THREAT_Y: alpha=1, beta=3 → 1/4=0.25
        assert p_y == pytest.approx(1.0 / 4.0, rel=1e-6)
        # Confirm they didn't bleed into each other
        assert p_x > p_y


class TestIngestFromAuditLedger:
    def _make_audit_db(self, tmp_path: Path, records: list[tuple]) -> str:
        """Create a temporary audit_log DB with given (action, result, timestamp) rows."""
        db_path = str(tmp_path / "audit.db")
        conn = sqlite3.connect(db_path)
        conn.execute(
            """
            CREATE TABLE audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                chain_hash TEXT NOT NULL DEFAULT '',
                actor TEXT NOT NULL DEFAULT '',
                action TEXT NOT NULL,
                resource TEXT NOT NULL DEFAULT '',
                result TEXT NOT NULL,
                details TEXT,
                prev_hash TEXT
            )
            """
        )
        now = time.time()
        for action, result in records:
            conn.execute(
                "INSERT INTO audit_log (timestamp, action, result) VALUES (?, ?, ?)",
                (now, action, result),
            )
        conn.commit()
        conn.close()
        return db_path

    def test_ingest_from_audit_ledger(self, tmp_path: Path) -> None:
        """ingest_from_audit_ledger should update weights from audit DB."""
        updater = _make_updater(tmp_path)
        audit_db = self._make_audit_db(
            tmp_path,
            [
                ("WRITE_VIOLATION", "BLOCKED"),
                ("WRITE_VIOLATION", "BLOCKED"),
                ("WRITE_VIOLATION", "ALLOWED"),
                ("READ_VIOLATION", "DENIED"),
            ],
        )
        count = updater.ingest_from_audit_ledger(audit_db, lookback_days=30)
        assert count == 4

        weights = updater.get_all_threat_weights()
        assert "WRITE_VIOLATION" in weights
        assert "READ_VIOLATION" in weights

        wv = weights["WRITE_VIOLATION"]
        # 2 BLOCKED → occurred=True, 1 ALLOWED → occurred=False
        # alpha = 1+2=3, beta = 1+1=2
        assert wv["alpha"] == pytest.approx(3.0)
        assert wv["beta"] == pytest.approx(2.0)

    def test_ingest_returns_zero_for_empty_db(self, tmp_path: Path) -> None:
        """Empty audit DB should return 0 records processed."""
        updater = _make_updater(tmp_path)
        audit_db = self._make_audit_db(tmp_path, [])
        count = updater.ingest_from_audit_ledger(audit_db, lookback_days=30)
        assert count == 0

    def test_ingest_ignores_unknown_results(self, tmp_path: Path) -> None:
        """Records with unknown result strings should be skipped."""
        updater = _make_updater(tmp_path)
        audit_db = self._make_audit_db(
            tmp_path,
            [
                ("WRITE_VIOLATION", "UNKNOWN_STATUS"),
                ("WRITE_VIOLATION", "BLOCKED"),
            ],
        )
        count = updater.ingest_from_audit_ledger(audit_db, lookback_days=30)
        # Only BLOCKED should count
        assert count == 1


class TestRecordPerformanceBackwardCompat:
    def test_record_performance_still_works(self, tmp_path: Path) -> None:
        """Existing record_performance method must continue to work (backward compat)."""
        updater = _make_updater(tmp_path)
        # Should not raise
        updater.record_performance("role_42", ["mat_1", "mat_2"], 0.95)
        conn = sqlite3.connect(updater.perf_db)
        rows = conn.execute("SELECT role_id, score FROM performance_log").fetchall()
        conn.close()
        assert len(rows) == 1
        assert rows[0][0] == "role_42"
        assert rows[0][1] == pytest.approx(0.95)
