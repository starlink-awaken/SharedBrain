from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Layer: L3
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Immunity Integration ≡ Test
# 内涵 ≝ {Test, Immunity, Integration}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestImmunityIntegration)}
# 功能 ⊢ {Test_Immunity, Immunity_Integration, Integration_Init}
# =============================================================================



import sqlite3

from organs.D_Immunity.organs.causality_resonance_engine import CRE
from organs.D_Immunity.organs.devil_audit_gate import Devil
from organs.D_Immunity.organs.immunity_guard import ImmunityGuard

# =============================================================================
# TestImmunityGuardLifecycle
# =============================================================================


class TestImmunityGuardLifecycle:
    """End-to-end lifecycle tests for the ImmunityGuard organ."""

    def test_full_threat_lifecycle(self, tmp_path):
        """Init guard, log a threat, verify current TL, confirm audit record in DB."""
        guard = ImmunityGuard(db_path=str(tmp_path / "immunity.db"))

        # Log a TL-2 informational threat
        guard.log_threat(
            agent_id="test-agent-001",
            event="TEST_EVENT",
            args=("arg1",),
            threat_level=2,
        )

        # get_current_threat_level() returns the persisted system threat level
        tl = guard.get_current_threat_level()
        assert isinstance(tl, int)
        assert 0 <= tl <= 5

        # Verify the audit record exists in the DB
        db_path = tmp_path / "immunity.db"
        assert db_path.exists()
        with sqlite3.connect(str(db_path)) as conn:
            row = conn.execute(
                "SELECT agent_id, event, threat_level FROM audit_logs "
                "WHERE agent_id = 'test-agent-001' AND event = 'TEST_EVENT'"
            ).fetchone()
        assert row is not None, "Audit log entry must be persisted"
        assert row[0] == "test-agent-001"
        assert row[2] == 2

    def test_quarantine_and_cleanup(self, tmp_path, monkeypatch):
        """Quarantine a file, verify moved, cleanup with max_age=0, verify cleaned."""
        q_dir = tmp_path / "quarantine"
        q_dir.mkdir()
        monkeypatch.setenv("BOS_QUARANTINE_DIR", str(q_dir))

        guard = ImmunityGuard(db_path=str(tmp_path / "immunity.db"))

        # Create a temp "organ" file to quarantine
        bad_organ = tmp_path / "bad_organ.py"
        bad_organ.write_text("# simulated malicious code\n")
        assert bad_organ.exists()

        ok = guard.quarantine_organ(str(bad_organ), reason="integration-test")
        assert ok is True
        # Original file should be gone
        assert not bad_organ.exists()
        # Quarantine dir should contain the moved file
        quarantined = list(q_dir.iterdir())
        assert len(quarantined) == 1

        # Cleanup with max_age_days=0 should remove everything just quarantined
        result = guard.cleanup_quarantine(max_age_days=0)
        assert result["deleted"] >= 1
        assert result["errors"] == 0
        # File should now be gone from quarantine dir
        assert not quarantined[0].exists()

    def test_audit_ledger_hash_chain_integrity(self, tmp_path):
        """Write 5 audit records via AuditLedger and verify hash chain integrity."""
        from organs.D_Immunity.organs.audit_ledger import AuditLedger

        ledger = AuditLedger(db_path=str(tmp_path / "audit.db"))

        for i in range(5):
            ledger.log_action(
                actor=f"agent-{i}",
                action="write",
                resource=f"data/file_{i}.json",
                result="SUCCESS",
                details={"seq": i},
            )

        valid, errors = ledger.verify_integrity()
        assert valid is True, f"Hash chain should be intact; errors: {errors}"
        assert errors == [], f"Expected no chain errors, got: {errors}"

    def test_repair_token_lifecycle(self, tmp_path):
        """Issue repair token, verify valid, revoke it, verify revoked."""
        guard = ImmunityGuard(db_path=str(tmp_path / "immunity.db"))

        token_id = guard.issue_repair_token(
            agent_id="@Prime",
            target_path="organs/some_organ.py",
            duration=3600,
        )
        assert isinstance(token_id, str)
        assert len(token_id) > 0

        # Token should be valid immediately after issuance
        assert guard._has_valid_repair_token("@Prime", "organs/some_organ.py")

        # Revoke the token
        revoked = guard.revoke_repair_token(token_id)
        assert revoked is True

        # After revocation the token must no longer be valid
        assert not guard._has_valid_repair_token("@Prime", "organs/some_organ.py")


# =============================================================================
# TestDevilAuditGateIntegration
# =============================================================================


class TestDevilAuditGateIntegration:
    """Integration tests for the DevilAuditGate organ."""

    def test_auto_convergence_full_flow(self):
        """Organ-level diff → evaluate_auto_convergence → valid strategy returned."""
        diff = {
            "modified_files": ["organs/D-Immunity/organs/some_organ.py"],
            "patch_content": "# routine fix",
        }
        result = Devil.evaluate_auto_convergence(diff)
        assert "strategy" in result
        assert result["strategy"] in ("AUTO", "WARN", "MANUAL")
        assert "assessed_tl" in result

    def test_audit_batch_multiple_diffs(self):
        """3 diffs (one hardcoded-path, two clean) → mixed approved results."""
        diffs = [
            # Bad: contains a hardcoded absolute path
            {
                "added_files": ["bad.py"],
                "patch_content": "path = '/Users/admin/secrets.txt'",
            },
            # Good
            {
                "modified_files": ["clean_a.py"],
                "patch_content": "x = os.environ.get('DATA_DIR')",
            },
            # Good
            {
                "modified_files": ["clean_b.py"],
                "patch_content": "import pathlib\nroot = pathlib.Path(__file__).parent",
            },
        ]
        results = Devil.audit_batch("test-agent", diffs)
        assert len(results) == 3
        # First diff must be rejected
        assert results[0]["approved"] is False
        # Remaining diffs must be approved
        assert results[1]["approved"] is True
        assert results[2]["approved"] is True

    def test_sacred_path_triggers_manual(self):
        """Diff touching Z-Core genome paths must force MANUAL convergence strategy."""
        diff = {
            "modified_files": ["nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-01_axiom.md"],
            "patch_content": "minor edit",
        }
        result = Devil.evaluate_auto_convergence(diff)
        assert result["strategy"] == "MANUAL", (
            f"Z-Core path must require MANUAL review; got {result['strategy']}"
        )
        assert result["assessed_tl"] >= 4

    def test_clean_diff_approved(self):
        """Clean diff with no violations must be approved by audit_change."""
        diff = {
            "added_files": ["tests/unit/test_new.py"],
            "patch_content": "import pytest\n\ndef test_dummy():\n    assert True",
        }
        result = Devil.audit_change("clean-agent", diff)
        assert result["approved"] is True
        assert result["suggested_action"] == "APPROVE"


# =============================================================================
# TestCausalityResonanceEngineIntegration
# =============================================================================


class TestCausalityResonanceEngineIntegration:
    """Integration tests for the CausalityResonanceEngine organ (CRE singleton)."""

    def test_verify_authority_chain_valid_file(self, tmp_path):
        """Temp .md with Authority pointing to an existing file → (True, 'OK:...')."""
        # AGENTS.md exists at the BOS_ROOT level
        md_file = tmp_path / "test_valid.md"
        md_file.write_text(
            "---\nType: Test\nStatus: ACTIVE\nAuthority: AGENTS.md\n---\n\nBody text."
        )

        ok, msg = CRE.verify_authority_chain(str(md_file))
        assert ok is True, f"Expected valid chain but got: {msg}"
        assert msg.startswith("OK:")

    def test_verify_authority_chain_broken(self, tmp_path):
        """Temp .md with Authority pointing to a nonexistent path → (False, 'AUTHORITY_CHAIN_BROKEN:...')."""
        md_file = tmp_path / "test_broken.md"
        md_file.write_text(
            "---\nType: Test\nStatus: ACTIVE\n"
            "Authority: nucleus/does-not-exist/phantom.md\n---\n\nBody."
        )

        ok, msg = CRE.verify_authority_chain(str(md_file))
        assert ok is False, "Expected broken chain"
        assert "AUTHORITY_CHAIN_BROKEN" in msg

    def test_emit_ripple_writes_to_db(self, tmp_path, monkeypatch):
        """emit_ripple writes a CRE_RIPPLE row to the event log DB."""
        import organs.D_Immunity.organs.causality_resonance_engine as cre_module

        db_path = tmp_path / "events" / "event_log.db"
        db_path.parent.mkdir(parents=True, exist_ok=True)

        # Redirect CRE to use the temp event DB
        monkeypatch.setattr(cre_module, "_find_event_db", lambda: db_path)

        cre_module.CRE.emit_ripple("test/source_file.md", "INTEGRATION_TEST_RIPPLE")

        assert db_path.exists(), "Event DB must be created by emit_ripple"

        with sqlite3.connect(str(db_path)) as conn:
            row = conn.execute(
                "SELECT source, event_type FROM events WHERE event_type = 'CRE_RIPPLE'"
            ).fetchone()

        assert row is not None, "CRE_RIPPLE row must exist in events table"
        assert row[0] == "test/source_file.md"
        assert row[1] == "CRE_RIPPLE"

    def test_audit_authority_chains_bulk(self, tmp_path):
        """audit_authority_chains on 3 paths returns a dict with all paths as keys."""
        # Path 1: Valid — AGENTS.md exists
        valid_md = tmp_path / "valid.md"
        valid_md.write_text("---\nType: Test\nAuthority: AGENTS.md\n---\n\nContent.")

        # Path 2: Broken — nonexistent authority
        broken_md = tmp_path / "broken.md"
        broken_md.write_text("---\nType: Test\nAuthority: nonexistent/ghost.md\n---\n\nContent.")

        # Path 3: No authority field → passes
        no_auth_md = tmp_path / "no_auth.md"
        no_auth_md.write_text("---\nType: Test\nStatus: ACTIVE\n---\n\nContent.")

        paths = [str(valid_md), str(broken_md), str(no_auth_md)]
        result = CRE.audit_authority_chains(paths)

        assert isinstance(result, dict)
        assert set(result.keys()) == set(paths)

        ok_v, msg_v = result[str(valid_md)]
        assert ok_v is True, f"valid.md should pass; got: {msg_v}"

        ok_b, msg_b = result[str(broken_md)]
        assert ok_b is False, f"broken.md should fail; got: {msg_b}"

        ok_n, msg_n = result[str(no_auth_md)]
        assert ok_n is True, f"no_auth.md should pass; got: {msg_n}"
