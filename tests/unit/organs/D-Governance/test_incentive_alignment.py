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
# Test Incentive Alignment ≡ Test
# 内涵 ≝ {Test, Incentive, Alignment}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestIncentiveAlignment)}
# 功能 ⊢ {Test_Incentive, Incentive_Alignment, Alignment_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import importlib

import pytest

_mod = importlib.import_module("organs.D_Governance.organs.incentive_alignment")
IncentiveAlignmentEngine = _mod.IncentiveAlignmentEngine
Incentive = _mod.Incentive
AlignmentScore = _mod.AlignmentScore


class TestIncentiveAlignmentEngine:
    def _make(self) -> _mod.IncentiveAlignmentEngine:
        eng = IncentiveAlignmentEngine()
        eng.define_goal("g1", ["code_review", "write_tests"], 10.0)
        return eng

    def test_define_goal(self):
        eng = IncentiveAlignmentEngine()
        eng.define_goal("g1", ["a", "b"], 5.0)
        progress = eng.get_goal_progress("g1")
        assert set(progress["desired_actions"]) == {"a", "b"}

    def test_record_aligned_action(self):
        eng = self._make()
        reward = eng.record_action("agent1", "code_review")
        assert reward == 10.0

    def test_record_misaligned_action(self):
        eng = self._make()
        reward = eng.record_action("agent1", "play_games")
        assert reward == 0.0

    def test_get_alignment(self):
        eng = self._make()
        eng.record_action("a1", "code_review")
        eng.record_action("a1", "code_review")
        eng.record_action("a1", "slack_off")
        score = eng.get_alignment("a1")
        assert score.alignment == pytest.approx(2 / 3)
        assert score.total_rewards == 20.0
        assert score.actions_count == 3

    def test_get_alignment_no_actions(self):
        eng = self._make()
        score = eng.get_alignment("nobody")
        assert score.alignment == 0.0
        assert score.actions_count == 0

    def test_leaderboard(self):
        eng = self._make()
        eng.record_action("good", "code_review")
        eng.record_action("bad", "slack_off")
        board = eng.get_leaderboard()
        assert board[0].agent_id == "good"
        assert board[0].alignment > board[1].alignment

    def test_misaligned_agents(self):
        eng = self._make()
        eng.record_action("good", "code_review")
        eng.record_action("bad", "slack_off")
        eng.record_action("bad", "slack_off")
        misaligned = eng.get_misaligned_agents()
        assert "bad" in misaligned
        assert "good" not in misaligned

    def test_goal_progress(self):
        eng = self._make()
        eng.record_action("a1", "code_review")
        eng.record_action("a2", "write_tests")
        progress = eng.get_goal_progress("g1")
        assert progress["total_aligned_actions"] == 2
        assert progress["total_reward_distributed"] == 20.0

    def test_goal_progress_missing(self):
        eng = self._make()
        with pytest.raises(KeyError):
            eng.get_goal_progress("bad_goal")

    def test_adjust_rewards(self):
        eng = self._make()
        eng.adjust_rewards("g1", 20.0)
        reward = eng.record_action("a1", "code_review")
        assert reward == 20.0

    def test_adjust_rewards_missing_goal(self):
        eng = self._make()
        with pytest.raises(KeyError):
            eng.adjust_rewards("nope", 5.0)
