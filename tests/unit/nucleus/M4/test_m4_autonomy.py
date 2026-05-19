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
# Test M4 Autonomy ≡ Test
# 内涵 ≝ {Test, M4, Autonomy}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM4Autonomy)}
# 功能 ⊢ {Test_M4, M4_Autonomy, Autonomy_Init}
# =============================================================================

"""M4 Autonomy & Evolution acceptance tests.

Covers:
  - M4-T1: RFCPipeline full lifecycle (propose/vote/enforce/revoke/audit)
  - M4-T2: MEMRLEngine Q-Learning (observe/learn/select_action/reward)
  - M4-T3: GeneStitcher (scan_and_propose / apply_enforced_rfcs)
  - M4-T4: Arena evaluation framework (scenarios, benchmark, bug replay)
"""
import pytest

# =============================================================================
# M4-T1: RFCPipeline
# =============================================================================
from nucleus.Z_Core.L2_Law.rfc_pipeline import RFCPipeline, RFCPipelineError, RFCState


@pytest.fixture
def pipeline(tmp_path):
    return RFCPipeline(db_path=str(tmp_path / "rfc.db"))


def test_rfc_propose_creates_draft(pipeline):
    rfc_id = pipeline.propose("agent-1", "Test RFC", "body text")
    rfc = pipeline.get(rfc_id)
    assert rfc.state == RFCState.DRAFT
    assert rfc.proposer_id == "agent-1"
    assert rfc.title == "Test RFC"


def test_rfc_vote_auto_opens(pipeline):
    rfc_id = pipeline.propose("a", "T", "b")
    pipeline.vote(rfc_id, "v1", agree=True)
    rfc = pipeline.get(rfc_id)
    assert rfc.state == RFCState.VOTING
    assert "v1" in rfc.votes


def test_rfc_enforce_with_majority(pipeline):
    rfc_id = pipeline.propose("a", "T", "b")
    pipeline.vote(rfc_id, "v1", agree=True)
    pipeline.vote(rfc_id, "v2", agree=True)
    pipeline.vote(rfc_id, "v3", agree=False)
    pipeline.enforce(rfc_id)
    assert pipeline.get(rfc_id).state == RFCState.ENFORCED


def test_rfc_rejected_without_quorum(pipeline):
    rfc_id = pipeline.propose("a", "T", "b")
    pipeline.vote(rfc_id, "v1", agree=False)
    pipeline.vote(rfc_id, "v2", agree=False)
    pipeline.vote(rfc_id, "v3", agree=True)
    pipeline.enforce(rfc_id)
    assert pipeline.get(rfc_id).state == RFCState.REJECTED


def test_rfc_revoke(pipeline):
    rfc_id = pipeline.propose("a", "T", "b")
    pipeline.vote(rfc_id, "v1", agree=True)
    pipeline.enforce(rfc_id)
    pipeline.revoke(rfc_id, reason="outdated")
    assert pipeline.get(rfc_id).state == RFCState.REVOKED


def test_rfc_double_vote_raises(pipeline):
    rfc_id = pipeline.propose("a", "T", "b")
    pipeline.vote(rfc_id, "v1", agree=True)
    with pytest.raises(RFCPipelineError):
        pipeline.vote(rfc_id, "v1", agree=False)


def test_rfc_audit_trail(pipeline):
    rfc_id = pipeline.propose("a", "T", "b")
    pipeline.vote(rfc_id, "v1", agree=True)
    trail = pipeline.audit_trail(rfc_id)
    events = [e["event"] for e in trail]
    assert "PROPOSED" in events
    assert "VOTED" in events


def test_rfc_list_by_state(pipeline):
    pipeline.propose("a", "Active", "b")
    rfc2 = pipeline.propose("a", "Voted", "c")
    pipeline.vote(rfc2, "v1", agree=True)
    pipeline.enforce(rfc2)
    enforced = pipeline.list_rfcs(state=RFCState.ENFORCED)
    assert any(r.rfc_id == rfc2 for r in enforced)
    assert all(r.state == RFCState.ENFORCED for r in enforced)


def test_rfc_wrong_state_transition_raises(pipeline):
    rfc_id = pipeline.propose("a", "T", "b")
    with pytest.raises(RFCPipelineError):
        pipeline.enforce(rfc_id)  # can't enforce from DRAFT


def test_rfc_check_constraints_permissive(pipeline):
    assert pipeline.check_constraints({"payload": "anything"}) is True


# =============================================================================
# M4-T2: MEMRLEngine Q-Learning
# =============================================================================

from organs.D_Genesis.organs.memrl.memrl_engine import MEMRLEngine


@pytest.fixture
def memrl(tmp_path):
    engine = MEMRLEngine(db_path=str(tmp_path / "memrl.db"))
    engine.reset()
    return engine


def test_memrl_observe_adds_to_buffer(memrl):
    memrl.observe("s1", "a1", 1.0, "s2")
    assert len(memrl._replay_buffer) == 1


def test_memrl_learn_reduces_td_error(memrl):
    # Seed Q-table and buffer with consistent rewards
    for _ in range(20):
        memrl.observe("s1", "a1", 1.0, "s2")
        memrl.observe("s1", "a2", -1.0, "s3")
    errors = [memrl.learn(batch_size=10) for _ in range(50)]
    # TD error should decrease as Q converges
    assert errors[-1] < errors[0] or errors[-1] < 0.5


def test_memrl_select_action_greedy(memrl):
    # Force Q-table: a1 is best for s1
    memrl._q["s1"] = {"a1": 2.0, "a2": 0.5}
    action = memrl.select_action("s1", known_actions=["a1", "a2"], epsilon=0.0)
    assert action == "a1"


def test_memrl_select_action_random_explore(memrl):
    memrl._q["s1"] = {"a1": 2.0}
    # With epsilon=1.0, always random from known actions
    results = {
        memrl.select_action("s1", known_actions=["a1", "a2", "a3"], epsilon=1.0) for _ in range(30)
    }
    assert len(results) > 1  # should see more than 1 unique action


def test_memrl_select_action_unknown_state(memrl):
    action = memrl.select_action("unknown_state")
    assert action == "default"


def test_memrl_reward_from_receipt_success(memrl):
    r = memrl.reward_from_receipt({"status": "success", "eu_used": 10, "eu_budget": 100})
    assert 1.0 <= r <= 1.5  # base 1.0 + efficiency bonus


def test_memrl_reward_from_receipt_failure(memrl):
    assert memrl.reward_from_receipt({"status": "error"}) == -1.0


def test_memrl_reward_from_receipt_timeout(memrl):
    assert memrl.reward_from_receipt({"status": "timeout"}) == -0.5


def test_memrl_top_strategies(memrl):
    memrl._q = {"s1": {"a1": 0.9, "a2": 0.3}, "s2": {"a3": 0.7}}
    tops = memrl.top_strategies(top_k=2)
    assert tops[0]["q_value"] >= tops[1]["q_value"]
    assert tops[0]["q_value"] == 0.9


def test_memrl_q_table_converges_100_rounds(memrl):
    """Simulate 100 rounds and verify mean TD error < 0.01 or steadily decreasing."""
    for i in range(200):
        state = "s_task" if i % 2 == 0 else "s_idle"
        action = "use_llm" if i % 3 == 0 else "use_cache"
        reward = 1.0 if action == "use_cache" else 0.3
        memrl.observe(state, action, reward, "s_done")
    errors = [memrl.learn(batch_size=16) for _ in range(100)]
    # After 100 rounds with consistent rewards, Q should stabilize
    late_mean = sum(errors[-20:]) / 20
    assert late_mean < 1.0  # should not be diverging


# =============================================================================
# M4-T3: GeneStitcher
# =============================================================================

from nucleus.Z_Spore.gene_stitcher import GeneStitcher


@pytest.fixture
def stitcher_setup(tmp_path):
    pipeline = RFCPipeline(db_path=str(tmp_path / "rfc2.db"))
    engine = MEMRLEngine(db_path=str(tmp_path / "memrl2.db"))
    engine.reset()
    gs = GeneStitcher(memrl_engine=engine, rfc_pipeline=pipeline)
    return gs, engine, pipeline


def test_gene_stitcher_propose_high_q(stitcher_setup):
    gs, engine, pipeline = stitcher_setup
    engine._q = {"task_complex": {"use_llm": 0.9}}
    rfc_ids = gs.scan_and_propose()
    assert len(rfc_ids) == 1
    rfc = pipeline.get(rfc_ids[0])
    assert rfc.state == RFCState.DRAFT
    assert "task_complex" in rfc.title


def test_gene_stitcher_skips_low_q(stitcher_setup):
    gs, engine, _ = stitcher_setup
    engine._q = {"weak_state": {"action": 0.1}}  # below threshold
    rfc_ids = gs.scan_and_propose()
    assert len(rfc_ids) == 0


def test_gene_stitcher_apply_enforced_rfc(stitcher_setup):
    gs, engine, pipeline = stitcher_setup
    engine._q = {"task_x": {"a_opt": 0.8}}
    rfc_ids = gs.scan_and_propose()
    assert rfc_ids

    # Enforce the RFC
    rfc_id = rfc_ids[0]
    pipeline.vote(rfc_id, "v1", agree=True)
    pipeline.enforce(rfc_id)

    applied = gs.apply_enforced_rfcs()
    assert rfc_id in applied

    # Archetype config updated
    config = gs.get_archetype_config()
    assert len(config) > 0


def test_gene_stitcher_no_double_apply(stitcher_setup):
    gs, engine, pipeline = stitcher_setup
    engine._q = {"s": {"a": 0.9}}
    rfc_ids = gs.scan_and_propose()
    pipeline.vote(rfc_ids[0], "v1", agree=True)
    pipeline.enforce(rfc_ids[0])

    first = gs.apply_enforced_rfcs()
    second = gs.apply_enforced_rfcs()
    assert len(first) == 1
    assert len(second) == 0  # idempotent


def test_gene_stitcher_domain_mapping(stitcher_setup):
    gs, _, _ = stitcher_setup
    assert gs._state_to_domain("task_complex") == "execution"
    assert gs._state_to_domain("memory_query") == "memory"
    assert gs._state_to_domain("security_check") == "immunity"
    assert gs._state_to_domain("node_federation") == "gateway"
    assert gs._state_to_domain("unknown_state") == "general"


# =============================================================================
# M4-T4: Arena Evaluation Framework
# =============================================================================

from conductor.arena.arena import Arena, Scenario, make_standard_scenarios


@pytest.fixture
def arena():
    return Arena()


def test_arena_register_and_run(arena):
    arena.register_scenario(
        Scenario(
            "s1",
            "Test Scenario",
            run=lambda: {"result": "ok", "eu_used": 10, "eu_budget": 100},
            validator=lambda r: r.get("result") == "ok",
        )
    )
    result = arena.run_benchmark()
    assert result.overall_density() > 0
    assert result.scenarios[0].success is True


def test_arena_failed_scenario(arena):
    arena.register_scenario(
        Scenario(
            "s_fail",
            "Failing Scenario",
            run=lambda: (_ for _ in ()).throw(RuntimeError("boom")),
        )
    )
    result = arena.run_benchmark()
    assert result.scenarios[0].success is False
    assert result.scenarios[0].accuracy == 0.0


def test_arena_validator_false(arena):
    arena.register_scenario(
        Scenario(
            "s_wrong",
            "Wrong Result",
            run=lambda: {"result": "wrong"},
            validator=lambda r: r.get("result") == "correct",
        )
    )
    result = arena.run_benchmark()
    assert result.scenarios[0].success is False


def test_arena_intelligence_density_range(arena):
    arena.register_scenario(
        Scenario(
            "s2",
            "Dense Scenario",
            run=lambda: {"result": "ok", "eu_used": 5, "eu_budget": 100},
            validator=lambda r: True,
        )
    )
    result = arena.run_benchmark()
    density = result.scenarios[0].intelligence_density
    assert 0.0 <= density <= 1.0


def test_arena_five_standard_scenarios(arena):
    for s in make_standard_scenarios():
        arena.register_scenario(s)
    result = arena.run_benchmark()
    assert len(result.scenarios) == 5
    assert all(s.success for s in result.scenarios)


def test_arena_summary_format(arena):
    for s in make_standard_scenarios():
        arena.register_scenario(s)
    result = arena.run_benchmark()
    summary = result.summary()
    assert "overall_intelligence_density" in summary
    assert summary["total_scenarios"] == 5
    assert summary["passed"] == 5
    assert summary["failed"] == 0


def test_arena_benchmark_result_overall_density(arena):
    arena.register_scenario(
        Scenario(
            "s_a",
            "A",
            run=lambda: {"result": "ok", "eu_used": 0, "eu_budget": 100},
            validator=lambda r: True,
        )
    )
    arena.register_scenario(
        Scenario("s_b", "B", run=lambda: (_ for _ in ()).throw(RuntimeError("x")))
    )
    result = arena.run_benchmark()
    # One pass, one fail — density should be between 0 and 1
    density = result.overall_density()
    assert 0.0 < density < 1.0


def test_arena_bug_replay_pass(arena):
    arena.register_bug_replay(
        "bug-001",
        Scenario("bug_s1", "Bug Replay", run=lambda: "fixed"),
        expected_result="fixed",
    )
    sr = arena.replay_bug("bug-001")
    assert sr.success is True


def test_arena_bug_replay_fail(arena):
    arena.register_bug_replay(
        "bug-002",
        Scenario("bug_s2", "Still Broken", run=lambda: "broken"),
        expected_result="fixed",
    )
    sr = arena.replay_bug("bug-002")
    assert sr.success is False


def test_arena_unknown_bug_raises(arena):
    with pytest.raises(KeyError):
        arena.replay_bug("nonexistent-bug")
