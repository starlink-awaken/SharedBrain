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
# Test Bootstrap Transaction ≡ Test
# 内涵 ≝ {Test, Bootstrap, Transaction}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBootstrapTransaction)}
# 功能 ⊢ {Test_Bootstrap, Bootstrap_Transaction, Transaction_Init}
# =============================================================================

# ---
# domain: Z-Spore
# layer: test
# status: active
# ---

"""Tests for nucleus/Z-Spore/bootstrap_transaction.py"""

import os
import threading
from pathlib import Path

# Import under test — use absolute import via underscore alias
from nucleus.Z_Spore.bootstrap_transaction import (
    BootstrapSnapshot,
    BootstrapTransaction,
    TransactionResult,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_source(tmp: Path, name: str = "src.txt") -> Path:
    """Create a real file to serve as symlink source."""
    f = tmp / name
    f.write_text("content", encoding="utf-8")
    return f


def _make_link(tmp: Path, target_name: str, source: Path) -> Path:
    """Create a symlink ``tmp/target_name -> source``."""
    link = tmp / target_name
    link.symlink_to(os.path.relpath(source, link.parent))
    return link


# ---------------------------------------------------------------------------
# begin()
# ---------------------------------------------------------------------------


class TestBegin:
    def test_begin_creates_snapshot(self, tmp_path: Path) -> None:
        tx = BootstrapTransaction(tmp_path)
        snap = tx.begin()
        assert isinstance(snap, BootstrapSnapshot)
        assert snap.status == "created"
        assert snap.snapshot_id

    def test_begin_captures_existing_links(self, tmp_path: Path) -> None:
        src = _make_source(tmp_path, "real.txt")
        _make_link(tmp_path, "link.txt", src)
        tx = BootstrapTransaction(tmp_path)
        snap = tx.begin()
        assert len(snap.links) >= 1
        assert "link.txt" in snap.links


# ---------------------------------------------------------------------------
# execute()
# ---------------------------------------------------------------------------


class TestExecute:
    def test_execute_creates_links(self, tmp_path: Path) -> None:
        _src = _make_source(tmp_path, "origin.txt")
        tx = BootstrapTransaction(tmp_path)
        tx.begin()
        result = tx.execute({"dest.txt": "origin.txt"})
        assert result.success is True
        assert result.created_links == 1
        assert result.failed_links == 0
        assert (tmp_path / "dest.txt").is_symlink()

    def test_execute_atomic_rollback_on_failure(self, tmp_path: Path) -> None:
        """If a later link fails (missing source), earlier ones are rolled back."""
        _make_source(tmp_path, "good.txt")
        tx = BootstrapTransaction(tmp_path)
        tx.begin()
        result = tx.execute(
            {
                "link_good.txt": "good.txt",
                "link_bad.txt": "nonexistent.txt",
            }
        )
        assert result.success is False
        assert result.failed_links >= 1
        # The first link should have been rolled back
        assert not (tmp_path / "link_good.txt").is_symlink()


# ---------------------------------------------------------------------------
# verify()
# ---------------------------------------------------------------------------


class TestVerify:
    def test_verify_valid_links(self, tmp_path: Path) -> None:
        src = _make_source(tmp_path, "v.txt")
        tx = BootstrapTransaction(tmp_path)
        snap = tx.begin()
        # Manually add a valid link to the snapshot for verification
        _make_link(tmp_path, "vlink.txt", src)
        snap.links["vlink.txt"] = "v.txt"
        ok, errors = tx.verify()
        assert ok is True
        assert errors == []

    def test_verify_broken_links(self, tmp_path: Path) -> None:
        tx = BootstrapTransaction(tmp_path)
        snap = tx.begin()
        # Register a link that doesn't exist on disk
        snap.links["phantom.txt"] = "no_source.txt"
        ok, errors = tx.verify()
        assert ok is False
        assert len(errors) >= 1


# ---------------------------------------------------------------------------
# commit() / rollback()
# ---------------------------------------------------------------------------


class TestCommitRollback:
    def test_commit_clears_rollback(self, tmp_path: Path) -> None:
        _make_source(tmp_path, "s.txt")
        tx = BootstrapTransaction(tmp_path)
        tx.begin()
        tx.execute({"c.txt": "s.txt"})
        assert tx.commit() is True
        # After commit, rollback should be a no-op
        assert tx.rollback() is False

    def test_rollback_restores_state(self, tmp_path: Path) -> None:
        _src = _make_source(tmp_path, "orig.txt")
        tx = BootstrapTransaction(tmp_path)
        tx.begin()
        result = tx.execute({"r.txt": "orig.txt"})
        assert result.success is True
        assert (tmp_path / "r.txt").is_symlink()
        ok = tx.rollback()
        assert ok is True
        # Link should be removed (no prior state)
        assert not (tmp_path / "r.txt").exists()


# ---------------------------------------------------------------------------
# save / load snapshot
# ---------------------------------------------------------------------------


class TestSnapshot:
    def test_save_load_snapshot(self, tmp_path: Path) -> None:
        tx = BootstrapTransaction(tmp_path)
        snap = BootstrapSnapshot(
            snapshot_id="abc123",
            timestamp=1000.0,
            links={"a": "b"},
            status="created",
            errors=[],
        )
        path = tx.save_snapshot(snap, tmp_path / "snap.json")
        loaded = tx.load_snapshot(path)
        assert loaded.snapshot_id == snap.snapshot_id
        assert loaded.links == snap.links
        assert loaded.status == snap.status


# ---------------------------------------------------------------------------
# capture_state
# ---------------------------------------------------------------------------


class TestCaptureState:
    def test_capture_state_with_symlinks(self, tmp_path: Path) -> None:
        src = _make_source(tmp_path, "cs.txt")
        _make_link(tmp_path, "cslink.txt", src)
        tx = BootstrapTransaction(tmp_path)
        state = tx.capture_state(["cslink.txt"])
        assert "cslink.txt" in state
        assert state["cslink.txt"] is not None

    def test_capture_state_no_links(self, tmp_path: Path) -> None:
        tx = BootstrapTransaction(tmp_path)
        state = tx.capture_state(["nonexistent.txt"])
        assert state["nonexistent.txt"] is None


# ---------------------------------------------------------------------------
# Events
# ---------------------------------------------------------------------------


class TestEvents:
    def test_event_callbacks_fire(self, tmp_path: Path) -> None:
        captured: list[tuple[str, dict]] = []
        tx = BootstrapTransaction(tmp_path)
        tx.on_event("bootstrap_started", lambda t, d: captured.append((t, d)))
        tx.begin()
        assert len(captured) == 1
        assert captured[0][0] == "bootstrap_started"

    def test_event_multiple_callbacks(self, tmp_path: Path) -> None:
        calls_a: list[str] = []
        calls_b: list[str] = []
        tx = BootstrapTransaction(tmp_path)
        tx.on_event("bootstrap_started", lambda t, d: calls_a.append(t))
        tx.on_event("bootstrap_started", lambda t, d: calls_b.append(t))
        tx.begin()
        assert len(calls_a) == 1
        assert len(calls_b) == 1


# ---------------------------------------------------------------------------
# History / last snapshot
# ---------------------------------------------------------------------------


class TestHistory:
    def test_get_history(self, tmp_path: Path) -> None:
        _make_source(tmp_path, "h.txt")
        tx = BootstrapTransaction(tmp_path)
        tx.begin()
        tx.execute({"hl.txt": "h.txt"})
        history = tx.get_history()
        assert len(history) == 1
        assert isinstance(history[0], TransactionResult)

    def test_get_last_snapshot(self, tmp_path: Path) -> None:
        tx = BootstrapTransaction(tmp_path)
        assert tx.get_last_snapshot() is None
        tx.begin()
        assert tx.get_last_snapshot() is not None


# ---------------------------------------------------------------------------
# Full lifecycle
# ---------------------------------------------------------------------------


class TestLifecycle:
    def test_full_transaction_lifecycle(self, tmp_path: Path) -> None:
        events: list[str] = []
        _make_source(tmp_path, "a.txt")
        _make_source(tmp_path, "b.txt")

        tx = BootstrapTransaction(tmp_path)
        tx.on_event("bootstrap_started", lambda t, d: events.append(t))
        tx.on_event("link_created", lambda t, d: events.append(t))
        tx.on_event("bootstrap_completed", lambda t, d: events.append(t))

        snap = tx.begin()
        assert snap.status == "created"

        result = tx.execute({"la.txt": "a.txt", "lb.txt": "b.txt"})
        assert result.success is True
        assert result.created_links == 2
        assert result.rollback_available is True

        ok, errs = tx.verify()
        # Verify checks snapshot.links, which was set at begin() time
        # The links we just created aren't in the snapshot yet, so manually add
        snap.links["la.txt"] = "a.txt"
        snap.links["lb.txt"] = "b.txt"
        ok, errs = tx.verify()
        assert ok is True

        assert tx.commit() is True
        assert tx.rollback() is False  # no-op after commit

        assert "bootstrap_started" in events
        assert "link_created" in events
        assert "bootstrap_completed" in events


# ---------------------------------------------------------------------------
# Thread safety
# ---------------------------------------------------------------------------


class TestThreadSafety:
    def test_thread_safety(self, tmp_path: Path) -> None:
        """Concurrent begin+execute should not corrupt internal state."""
        for i in range(5):
            _make_source(tmp_path, f"ts_{i}.txt")

        errors: list[str] = []

        def worker(idx: int) -> None:
            try:
                tx = BootstrapTransaction(tmp_path)
                tx.begin()
                result = tx.execute({f"tl_{idx}.txt": f"ts_{idx}.txt"})
                if not result.success:
                    errors.append(f"worker {idx} failed")
            except Exception as exc:  # noqa: BLE001
                errors.append(f"worker {idx} exception: {exc}")

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)

        assert errors == [], f"Thread errors: {errors}"
        for i in range(5):
            assert (tmp_path / f"tl_{i}.txt").is_symlink()
