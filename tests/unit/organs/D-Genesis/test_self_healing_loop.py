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
# Test Self Healing Loop ≡ Test
# 内涵 ≝ {Test, Self, Healing, Loop}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestSelfHealingLoop)}
# 功能 ⊢ {Test_Self, Self_Healing, Healing_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---

import threading
import unittest

from organs.D_Genesis.organs.self_healing_loop import (
    ErrorSignal,
    HealingPatch,
    HealingPhase,
    HealingSession,
    SelfHealingLoop,
)


def _make_error(
    *,
    error_id: str = "err-1",
    error_type: str = "runtime",
    source: str = "organs/D-Genesis/organs/dummy.py",
    message: str = "ImportError: No module named 'foo'",
    traceback: str | None = None,
    severity: int = 3,
) -> ErrorSignal:
    return ErrorSignal(
        error_id=error_id,
        error_type=error_type,
        source=source,
        message=message,
        traceback=traceback,
        severity=severity,
    )


class _NoIOHealingLoop(SelfHealingLoop):
    """Subclass that stubs filesystem I/O for unit testing."""

    def __init__(self, config=None, *, fake_files: dict[str, str] | None = None):
        super().__init__(config)
        self._fake_fs: dict[str, str] = fake_files or {}

    def _read_source(self, path: str) -> str:
        return self._fake_fs.get(path, "")

    def _write_source(self, path: str, content: str) -> None:
        self._fake_fs[path] = content


# -----------------------------------------------------------------------
# Detection
# -----------------------------------------------------------------------


class TestDetect(unittest.TestCase):
    def setUp(self) -> None:
        self.loop = _NoIOHealingLoop()

    def test_detect_creates_session(self) -> None:
        error = _make_error()
        session = self.loop.detect(error)
        self.assertIsInstance(session, HealingSession)
        self.assertEqual(session.error.error_id, "err-1")
        self.assertEqual(session.phase, HealingPhase.DIAGNOSE)
        self.assertIsNotNone(session.session_id)

    def test_detect_low_severity_skips(self) -> None:
        error = _make_error(severity=0)
        session = self.loop.detect(error)
        self.assertEqual(session.phase, HealingPhase.FAILED)


# -----------------------------------------------------------------------
# Diagnosis
# -----------------------------------------------------------------------


class TestDiagnose(unittest.TestCase):
    def setUp(self) -> None:
        self.loop = _NoIOHealingLoop()

    def test_diagnose_import_error(self) -> None:
        error = _make_error(message="ImportError: No module named 'utils'")
        session = self.loop.detect(error)
        diag = self.loop.diagnose(session)
        self.assertEqual(diag["category"], "import_error")
        self.assertEqual(diag["strategy"], "add_missing_import")

    def test_diagnose_attribute_error(self) -> None:
        error = _make_error(message="AttributeError: 'Foo' object has no attribute 'bar'")
        session = self.loop.detect(error)
        diag = self.loop.diagnose(session)
        self.assertEqual(diag["category"], "attribute_error")
        self.assertEqual(diag["strategy"], "fix_attribute_access")

    def test_diagnose_type_error(self) -> None:
        error = _make_error(message="TypeError: unexpected keyword argument 'x'")
        session = self.loop.detect(error)
        diag = self.loop.diagnose(session)
        self.assertEqual(diag["category"], "type_error")
        self.assertEqual(diag["strategy"], "fix_type_mismatch")


# -----------------------------------------------------------------------
# Patch generation
# -----------------------------------------------------------------------


class TestGeneratePatch(unittest.TestCase):
    def setUp(self) -> None:
        self.loop = _NoIOHealingLoop(
            fake_files={"organs/D-Genesis/organs/dummy.py": "x = 1\n"},
        )

    def test_generate_patch_for_import(self) -> None:
        error = _make_error(message="ImportError: No module named 'foo'")
        session = self.loop.detect(error)
        diag = self.loop.diagnose(session)
        patches = self.loop.generate_patch(session, diag)
        self.assertGreaterEqual(len(patches), 1)
        self.assertIn("import foo", patches[0].patched_content)

    def test_generate_patch_confidence(self) -> None:
        error = _make_error(message="ImportError: No module named 'bar'")
        session = self.loop.detect(error)
        diag = self.loop.diagnose(session)
        patches = self.loop.generate_patch(session, diag)
        for p in patches:
            self.assertGreaterEqual(p.confidence, self.loop.MIN_PATCH_CONFIDENCE)


# -----------------------------------------------------------------------
# Audit
# -----------------------------------------------------------------------


class TestAuditPatch(unittest.TestCase):
    def setUp(self) -> None:
        self.loop = _NoIOHealingLoop()

    def test_audit_safe_patch(self) -> None:
        patch_obj = HealingPatch(
            patch_id="p1",
            error_id="err-1",
            description="add import",
            target_file="a.py",
            original_content="x = 1\n",
            patched_content="import foo\nx = 1\n",
            confidence=0.8,
        )
        result = self.loop.audit_patch(patch_obj)
        self.assertTrue(result["approved"])
        self.assertLessEqual(result["threat_level"], self.loop.AUDIT_THREAT_THRESHOLD)

    def test_audit_dangerous_patch_rejected(self) -> None:
        big_change = "\n".join(f"line_{i} = {i}" for i in range(100))
        patch_obj = HealingPatch(
            patch_id="p2",
            error_id="err-1",
            description="massive rewrite",
            target_file="a.py",
            original_content="x = 1\n",
            patched_content=big_change,
            confidence=0.3,
        )
        result = self.loop.audit_patch(patch_obj)
        self.assertFalse(result["approved"])
        self.assertGreater(result["threat_level"], self.loop.AUDIT_THREAT_THRESHOLD)


# -----------------------------------------------------------------------
# Apply
# -----------------------------------------------------------------------


class TestApplyPatch(unittest.TestCase):
    def setUp(self) -> None:
        self.loop = _NoIOHealingLoop(
            fake_files={"target.py": "old code\n"},
        )

    def test_apply_patch_saves_rollback(self) -> None:
        error = _make_error()
        session = self.loop.detect(error)
        patch_obj = HealingPatch(
            patch_id="p1",
            error_id="err-1",
            description="fix",
            target_file="target.py",
            original_content="old code\n",
            patched_content="new code\n",
            confidence=0.8,
        )
        self.loop.apply_patch(session, patch_obj)
        self.assertIn(session.session_id, self.loop._rollback_store)
        self.assertEqual(
            self.loop._rollback_store[session.session_id]["target.py"],
            "old code\n",
        )

    def test_apply_patch_updates_phase(self) -> None:
        error = _make_error()
        session = self.loop.detect(error)
        patch_obj = HealingPatch(
            patch_id="p1",
            error_id="err-1",
            description="fix",
            target_file="target.py",
            original_content="old code\n",
            patched_content="new code\n",
            confidence=0.8,
        )
        ok = self.loop.apply_patch(session, patch_obj)
        self.assertTrue(ok)
        self.assertEqual(session.phase, HealingPhase.VERIFY)


# -----------------------------------------------------------------------
# Verify
# -----------------------------------------------------------------------


class TestVerify(unittest.TestCase):
    def setUp(self) -> None:
        self.loop = _NoIOHealingLoop()

    def test_verify_success(self) -> None:
        error = _make_error()
        session = self.loop.detect(error)
        session.patches = [
            HealingPatch(
                patch_id="p1",
                error_id="err-1",
                description="fix",
                target_file="a.py",
                original_content="x = 1\n",
                patched_content="import foo\nx = 1\n",
                confidence=0.8,
            ),
        ]
        result = self.loop.verify(session)
        self.assertTrue(result["passed"])

    def test_verify_failure_triggers_rollback(self) -> None:
        loop = _NoIOHealingLoop(
            fake_files={"bad.py": "x = 1\n"},
        )
        error = _make_error(source="bad.py")
        session = loop.detect(error)
        bad_patch = HealingPatch(
            patch_id="p1",
            error_id="err-1",
            description="bad fix",
            target_file="bad.py",
            original_content="x = 1\n",
            patched_content="def (broken syntax\n",
            confidence=0.8,
        )
        loop.apply_patch(session, bad_patch)
        result = loop.verify(session)
        self.assertFalse(result["passed"])


# -----------------------------------------------------------------------
# Rollback
# -----------------------------------------------------------------------


class TestRollback(unittest.TestCase):
    def test_rollback_restores_original(self) -> None:
        loop = _NoIOHealingLoop(
            fake_files={"target.py": "old code\n"},
        )
        error = _make_error()
        session = loop.detect(error)
        patch_obj = HealingPatch(
            patch_id="p1",
            error_id="err-1",
            description="fix",
            target_file="target.py",
            original_content="old code\n",
            patched_content="new code\n",
            confidence=0.8,
        )
        loop.apply_patch(session, patch_obj)
        self.assertEqual(loop._fake_fs["target.py"], "new code\n")

        ok = loop.rollback(session)
        self.assertTrue(ok)
        self.assertEqual(loop._fake_fs["target.py"], "old code\n")
        self.assertTrue(session.rollback_performed)


# -----------------------------------------------------------------------
# Full cycle
# -----------------------------------------------------------------------


class TestFullCycle(unittest.TestCase):
    def test_full_heal_cycle_success(self) -> None:
        loop = _NoIOHealingLoop(
            fake_files={"organs/D-Genesis/organs/dummy.py": "x = 1\n"},
        )
        error = _make_error(
            message="ImportError: No module named 'foo'",
            source="organs/D-Genesis/organs/dummy.py",
        )
        session = loop.heal(error)
        self.assertEqual(session.phase, HealingPhase.COMPLETE)
        self.assertIsNotNone(session.completed_at)
        self.assertFalse(session.rollback_performed)

    def test_full_heal_cycle_audit_rejection(self) -> None:
        loop = _NoIOHealingLoop(
            fake_files={"organs/D-Genesis/organs/dummy.py": "x = 1\n"},
        )
        loop.AUDIT_THREAT_THRESHOLD = 0  # reject everything
        error = _make_error(
            message="ImportError: No module named 'baz'",
            source="organs/D-Genesis/organs/dummy.py",
        )
        session = loop.heal(error)
        self.assertEqual(session.phase, HealingPhase.FAILED)


# -----------------------------------------------------------------------
# Concurrency and retries
# -----------------------------------------------------------------------


class TestConcurrencyAndRetries(unittest.TestCase):
    def test_max_concurrent_sessions(self) -> None:
        loop = _NoIOHealingLoop()
        loop.MAX_CONCURRENT_SESSIONS = 2
        # Fill up active sessions (sessions that haven't been finalised)
        for i in range(2):
            err = _make_error(error_id=f"e-{i}", severity=3)
            s = loop.detect(err)
            # keep them active — don't finalize
            self.assertNotEqual(s.phase, HealingPhase.FAILED)

        # Third should be rejected
        err3 = _make_error(error_id="e-overflow", severity=3)
        s3 = loop.detect(err3)
        self.assertEqual(s3.phase, HealingPhase.FAILED)

    def test_max_retries(self) -> None:
        self.assertEqual(SelfHealingLoop.MAX_RETRIES, 3)


# -----------------------------------------------------------------------
# History and stats
# -----------------------------------------------------------------------


class TestHistoryAndStats(unittest.TestCase):
    def test_get_history(self) -> None:
        loop = _NoIOHealingLoop(
            fake_files={"organs/D-Genesis/organs/dummy.py": "x = 1\n"},
        )
        for i in range(3):
            err = _make_error(error_id=f"hist-{i}")
            loop.heal(err)
        history = loop.get_history(limit=2)
        self.assertEqual(len(history), 2)

    def test_get_stats(self) -> None:
        loop = _NoIOHealingLoop(
            fake_files={"organs/D-Genesis/organs/dummy.py": "x = 1\n"},
        )
        loop.heal(_make_error(error_id="s1", message="ImportError: No module named 'foo'"))
        loop.heal(_make_error(error_id="s2", severity=0))  # will fail (low sev)
        stats = loop.get_stats()
        self.assertEqual(stats["total"], 2)
        self.assertIn("success_rate", stats)
        self.assertIn("by_error_type", stats)
        self.assertIsInstance(stats["avg_time"], float)


# -----------------------------------------------------------------------
# Thread safety
# -----------------------------------------------------------------------


class TestThreadSafety(unittest.TestCase):
    def test_thread_safety(self) -> None:
        loop = _NoIOHealingLoop(
            fake_files={"organs/D-Genesis/organs/dummy.py": "x = 1\n"},
        )
        loop.MAX_CONCURRENT_SESSIONS = 50
        results: list[HealingSession] = []
        errors: list[Exception] = []

        def _worker(idx: int) -> None:
            try:
                err = _make_error(
                    error_id=f"thread-{idx}",
                    message="ImportError: No module named 'foo'",
                )
                s = loop.heal(err)
                results.append(s)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=_worker, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)

        self.assertEqual(len(errors), 0, f"Thread errors: {errors}")
        self.assertEqual(len(results), 10)
        for s in results:
            self.assertIn(
                s.phase,
                (HealingPhase.COMPLETE, HealingPhase.FAILED),
            )


if __name__ == "__main__":
    unittest.main()
