from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Gateway/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Possession Manager ≡ Test
# 内涵 ≝ {Test, PossessionManager}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestPossessionManager)}
# 功能 ⊢ {Test_Enter, Test_Exit, Test_Evict, Test_Heartbeat, Test_TTL}
# =============================================================================

"""
---
Type: organ
Status: active
Layer: D-Gateway
Summary: Unit tests for PossessionManager — agent possession lifecycle management.
Owner: SharedBrain
Version: 1.0.0
Authority: organs/D-Gateway/AGENTS.md
---

Tests validate the full possession lifecycle state machine:

State Transitions:
- enter_possession: IDLE → POSSESSED
- exit_possession:  POSSESSED → IDLE
- evict_possession: POSSESSED → EVICTED
- TTL expiry:       POSSESSED → EXPIRED (auto-detected on any method call)

Error Cases:
- Double-possession (enter when already POSSESSED) → PossessionError
- Missing 'identity' key in soul_data → PossessionError
- exit/evict with invalid session_id → PossessionError
- heartbeat with invalid session_id → PossessionError

Data Integrity:
- role_context() returns correct structured dict
- heartbeat() updates last_heartbeat timestamp
- env vars BOS_ROLE_ID + BOS_ROLE_CONTEXT set on enter, cleared on exit
"""

import os
import time
import unittest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_manager():
    """Instantiate a fresh PossessionManager for each test."""
    from organs.D_Gateway.organs.possession_manager import PossessionManager

    return PossessionManager()


def _make_soul(
    role_id: str = "test-role",
    persona: str = "TestAgent",
    capabilities: list | None = None,
    constraints: list | None = None,
    **identity_overrides,
) -> dict:
    """Build a minimal valid soul_data dict."""
    identity = {
        "role_id": role_id,
        "persona": persona,
        "capabilities": capabilities or ["read", "write"],
    }
    identity.update(identity_overrides)
    return {
        "identity": identity,
        "constraints": constraints or ["no_delete"],
    }


# ---------------------------------------------------------------------------
# 1. enter_possession — Happy path
# ---------------------------------------------------------------------------


class TestEnterPossession(unittest.TestCase):
    """enter_possession() with valid soul_data → returns PossessionSession."""

    def test_returns_possession_session(self):
        """A valid soul_data call returns a PossessionSession object."""
        from organs.D_Gateway.organs.possession_manager import PossessionSession

        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        self.assertIsInstance(session, PossessionSession)

    def test_session_state_is_possessed(self):
        """New session starts in POSSESSED state."""
        from nucleus.Z_Spore.interfaces.possession import PossessionState

        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        self.assertEqual(session.state, PossessionState.POSSESSED)

    def test_session_id_is_populated(self):
        """Session ID is a non-empty string."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        self.assertIsInstance(session.session_id, str)
        self.assertTrue(len(session.session_id) > 0)

    def test_role_id_matches_soul(self):
        """Session role_id equals soul_data['identity']['role_id']."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul(role_id="builder-alpha"))
        self.assertEqual(session.role_id, "builder-alpha")

    def test_env_var_bos_role_id_set(self):
        """BOS_ROLE_ID environment variable is set on enter."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul(role_id="env-role"))
        try:
            self.assertEqual(os.environ.get("BOS_ROLE_ID"), "env-role")
        finally:
            pm.exit_possession(session.session_id)

    def test_env_var_bos_role_context_set(self):
        """BOS_ROLE_CONTEXT environment variable is set as JSON on enter."""
        import json

        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        try:
            ctx_raw = os.environ.get("BOS_ROLE_CONTEXT", "")
            self.assertTrue(len(ctx_raw) > 0, "BOS_ROLE_CONTEXT should be set")
            ctx = json.loads(ctx_raw)
            self.assertIn("role_id", ctx)
        finally:
            pm.exit_possession(session.session_id)


# ---------------------------------------------------------------------------
# 2. enter_possession — Error cases
# ---------------------------------------------------------------------------


class TestEnterPossessionErrors(unittest.TestCase):
    """enter_possession() error guard cases."""

    def test_missing_identity_key_raises_possession_error(self):
        """soul_data without 'identity' raises PossessionError."""
        from organs.D_Gateway.organs.possession_manager import PossessionError

        pm = _make_manager()
        bad_soul = {"constraints": []}
        with self.assertRaises(PossessionError):
            pm.enter_possession(bad_soul)

    def test_double_possession_raises_possession_error(self):
        """Calling enter_possession when already possessed raises PossessionError."""
        from organs.D_Gateway.organs.possession_manager import PossessionError

        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        try:
            with self.assertRaises(PossessionError):
                pm.enter_possession(_make_soul(role_id="second-role"))
        finally:
            pm.exit_possession(session.session_id)

    def test_non_dict_soul_data_raises_possession_error(self):
        """Non-dict soul_data raises PossessionError."""
        from organs.D_Gateway.organs.possession_manager import PossessionError

        pm = _make_manager()
        with self.assertRaises(PossessionError):
            pm.enter_possession("not-a-dict")  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# 3. exit_possession
# ---------------------------------------------------------------------------


class TestExitPossession(unittest.TestCase):
    """exit_possession() lifecycle transitions."""

    def test_exit_transitions_state_to_idle(self):
        """After exit, current session is None (manager is in IDLE)."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        pm.exit_possession(session.session_id)
        self.assertIsNone(pm.get_current_session())

    def test_exit_clears_env_vars(self):
        """BOS_ROLE_ID and BOS_ROLE_CONTEXT are unset after exit."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        pm.exit_possession(session.session_id)
        self.assertNotIn("BOS_ROLE_ID", os.environ)
        self.assertNotIn("BOS_ROLE_CONTEXT", os.environ)

    def test_exit_invalid_session_id_raises_possession_error(self):
        """exit_possession() with unknown session_id raises PossessionError."""
        from organs.D_Gateway.organs.possession_manager import PossessionError

        pm = _make_manager()
        with self.assertRaises(PossessionError):
            pm.exit_possession("nonexistent-session-id")

    def test_exit_makes_is_possessed_false(self):
        """is_possessed() returns False after exit."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        pm.exit_possession(session.session_id)
        self.assertFalse(pm.is_possessed())


# ---------------------------------------------------------------------------
# 4. evict_possession
# ---------------------------------------------------------------------------


class TestEvictPossession(unittest.TestCase):
    """evict_possession() forcibly terminates a session."""

    def test_evict_sets_state_to_evicted(self):
        """After eviction, session state is EVICTED."""
        from nucleus.Z_Spore.interfaces.possession import PossessionState

        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        pm.evict_possession(session.session_id, reason="security-violation")
        # The returned session object should reflect EVICTED
        self.assertEqual(session.state, PossessionState.EVICTED)

    def test_evict_removes_active_session(self):
        """get_current_session() returns None after eviction."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        pm.evict_possession(session.session_id, reason="test-evict")
        self.assertIsNone(pm.get_current_session())

    def test_evict_nonexistent_session_raises_possession_error(self):
        """Evicting a non-existent session raises PossessionError."""
        from organs.D_Gateway.organs.possession_manager import PossessionError

        pm = _make_manager()
        with self.assertRaises(PossessionError):
            pm.evict_possession("ghost-session", reason="test")


# ---------------------------------------------------------------------------
# 5. get_current_session
# ---------------------------------------------------------------------------


class TestGetCurrentSession(unittest.TestCase):
    """get_current_session() state queries."""

    def test_returns_active_session_when_possessed(self):
        """get_current_session() returns the active PossessionSession."""
        from organs.D_Gateway.organs.possession_manager import PossessionSession

        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        try:
            current = pm.get_current_session()
            self.assertIsNotNone(current)
            self.assertIsInstance(current, PossessionSession)
            self.assertEqual(current.session_id, session.session_id)
        finally:
            pm.exit_possession(session.session_id)

    def test_returns_none_when_not_possessed(self):
        """get_current_session() returns None when no active session."""
        pm = _make_manager()
        self.assertIsNone(pm.get_current_session())


# ---------------------------------------------------------------------------
# 6. is_possessed
# ---------------------------------------------------------------------------


class TestIsPossessed(unittest.TestCase):
    """is_possessed() boolean queries."""

    def test_returns_true_when_active(self):
        """is_possessed() returns True with an active session."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        try:
            self.assertTrue(pm.is_possessed())
        finally:
            pm.exit_possession(session.session_id)

    def test_returns_false_when_not_possessed(self):
        """is_possessed() returns False when no session."""
        pm = _make_manager()
        self.assertFalse(pm.is_possessed())


# ---------------------------------------------------------------------------
# 7. heartbeat
# ---------------------------------------------------------------------------


class TestHeartbeat(unittest.TestCase):
    """heartbeat() updates last_heartbeat timestamp."""

    def test_heartbeat_updates_last_heartbeat(self):
        """heartbeat() bumps the last_heartbeat to (approximately) now."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        try:
            original_hb = session.last_heartbeat
            time.sleep(0.05)  # small delay to ensure measurable difference
            pm.heartbeat(session.session_id)
            self.assertGreater(session.last_heartbeat, original_hb)
        finally:
            pm.exit_possession(session.session_id)

    def test_heartbeat_invalid_session_raises_possession_error(self):
        """heartbeat() with unknown session_id raises PossessionError."""
        from organs.D_Gateway.organs.possession_manager import PossessionError

        pm = _make_manager()
        with self.assertRaises(PossessionError):
            pm.heartbeat("ghost-id")


# ---------------------------------------------------------------------------
# 8. TTL expiry
# ---------------------------------------------------------------------------


class TestTTLExpiry(unittest.TestCase):
    """Auto-expiry when TTL is exceeded."""

    def test_expired_session_auto_transitions_on_next_call(self):
        """Session with 0.001 s TTL auto-expires when is_possessed() is called."""
        from nucleus.Z_Spore.interfaces.possession import PossessionState

        pm = _make_manager()
        # Manually enter with extremely short TTL
        session = pm.enter_possession(_make_soul())
        session.ttl_seconds = 0.001  # 1 ms — will expire immediately
        time.sleep(0.01)  # ensure TTL is exceeded
        # Any state-checking call should auto-expire
        result = pm.is_possessed()
        self.assertFalse(result)
        self.assertEqual(session.state, PossessionState.EXPIRED)

    def test_get_current_session_returns_none_after_expiry(self):
        """get_current_session() returns None after TTL expiry."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        session.ttl_seconds = 0.001
        time.sleep(0.01)
        self.assertIsNone(pm.get_current_session())


# ---------------------------------------------------------------------------
# 9. role_context
# ---------------------------------------------------------------------------


class TestRoleContext(unittest.TestCase):
    """PossessionSession.role_context() returns correct structured dict."""

    def test_role_context_contains_role_id(self):
        """role_context() dict includes role_id."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul(role_id="ctx-role"))
        try:
            ctx = session.role_context()
            self.assertEqual(ctx["role_id"], "ctx-role")
        finally:
            pm.exit_possession(session.session_id)

    def test_role_context_contains_persona(self):
        """role_context() dict includes persona from identity."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul(persona="AlphaAgent"))
        try:
            ctx = session.role_context()
            self.assertEqual(ctx["persona"], "AlphaAgent")
        finally:
            pm.exit_possession(session.session_id)

    def test_role_context_contains_capabilities(self):
        """role_context() dict includes capabilities list from identity."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul(capabilities=["plan", "execute"]))
        try:
            ctx = session.role_context()
            self.assertEqual(ctx["capabilities"], ["plan", "execute"])
        finally:
            pm.exit_possession(session.session_id)

    def test_role_context_contains_constraints(self):
        """role_context() dict includes constraints from soul root."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul(constraints=["readonly", "no_network"]))
        try:
            ctx = session.role_context()
            self.assertEqual(ctx["constraints"], ["readonly", "no_network"])
        finally:
            pm.exit_possession(session.session_id)

    def test_role_context_contains_sovereignty_metadata(self):
        """role_context() should surface governance metadata for cockpit decisions."""
        pm = _make_manager()
        session = pm.enter_possession(
            _make_soul(
                owner="@Prime",
                parent_node_id="root-cockpit",
                governance_scope="cockpit",
                sovereignty_level="root-delegated",
            )
        )
        try:
            ctx = session.role_context()
            self.assertEqual(ctx["owner_id"], "@Prime")
            self.assertEqual(ctx["parent_node_id"], "root-cockpit")
            self.assertEqual(ctx["governance_scope"], "cockpit")
            self.assertEqual(ctx["sovereignty_level"], "root-delegated")
        finally:
            pm.exit_possession(session.session_id)

    def test_bos_role_context_env_contains_cockpit_mode(self):
        """BOS_ROLE_CONTEXT env should expose cockpit_mode for driving collective sessions."""
        import json

        pm = _make_manager()
        session = pm.enter_possession(
            _make_soul(
                owner="@Prime",
                governance_scope="cockpit",
                cockpit_mode=True,
            )
        )
        try:
            ctx = json.loads(os.environ["BOS_ROLE_CONTEXT"])
            self.assertTrue(ctx["cockpit_mode"])
            self.assertEqual(ctx["run_mode"], "possession")
        finally:
            pm.exit_possession(session.session_id)


class TestRuntimeProjection(unittest.TestCase):
    """Formal possession runtime projection should be available without env scraping."""

    def test_session_runtime_projection_contains_node_identity_and_role_context(self):
        """PossessionSession should expose a structured runtime projection."""
        pm = _make_manager()
        session = pm.enter_possession(
            _make_soul(
                role_id="projection-role",
                owner="@Prime",
                parent_node_id="cockpit-root",
                hive_id="personal-hive",
                governance_scope="cockpit",
                sovereignty_level="root-delegated",
                cockpit_mode=True,
            )
        )
        try:
            projection = session.runtime_projection()
            self.assertEqual(projection["session_id"], session.session_id)
            self.assertEqual(projection["state"], "POSSESSED")
            self.assertEqual(projection["role_context"]["role_id"], "projection-role")
            self.assertEqual(projection["node_identity"]["owner_id"], "@Prime")
            self.assertEqual(projection["node_identity"]["parent_node_id"], "cockpit-root")
            self.assertEqual(projection["node_identity"]["governance_scope"], "cockpit")
            self.assertEqual(projection["hive_id"], "personal-hive")
            self.assertEqual(projection["sovereignty_level"], "root-delegated")
            self.assertEqual(projection["control_plane"], "cockpit")
            self.assertEqual(projection["controller_session_id"], session.session_id)
            self.assertEqual(projection["controller_node_id"], "projection-role")
            self.assertEqual(projection["binding_mode"], "exclusive-single-session")
            self.assertEqual(projection["session_kind"], "cockpit")
            self.assertEqual(projection["run_mode"], "possession")
            self.assertEqual(projection["status"], "POSSESSED")
        finally:
            pm.exit_possession(session.session_id)

    def test_manager_current_runtime_projection_matches_active_session(self):
        """PossessionManager should expose the current runtime projection directly."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul(role_id="manager-projection"))
        try:
            projection = pm.get_current_runtime_projection()
            self.assertIsNotNone(projection)
            assert projection is not None
            self.assertEqual(projection["session_id"], session.session_id)
            self.assertEqual(projection["role_context"]["role_id"], "manager-projection")
            self.assertEqual(projection["state"], "POSSESSED")
        finally:
            pm.exit_possession(session.session_id)

    def test_manager_current_runtime_projection_clears_after_exit(self):
        """The formal runtime projection should clear when possession exits."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        pm.exit_possession(session.session_id)
        self.assertIsNone(pm.get_current_runtime_projection())

    def test_manager_current_runtime_projection_clears_after_expiry(self):
        """Expired possession should not leave a stale runtime projection behind."""
        pm = _make_manager()
        session = pm.enter_possession(_make_soul())
        session.ttl_seconds = 0.001
        time.sleep(0.01)
        self.assertIsNone(pm.get_current_runtime_projection())


if __name__ == "__main__":
    unittest.main()
