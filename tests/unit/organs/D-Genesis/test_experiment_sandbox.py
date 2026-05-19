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
# Test Experiment Sandbox ≡ Test
# 内涵 ≝ {Test, Experiment, Sandbox}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestExperimentSandbox)}
# 功能 ⊢ {Test_Experiment, Experiment_Sandbox, Sandbox_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---

import pytest

from organs.D_Genesis.organs.experiment_sandbox import (
    Experiment,
    ExperimentSandbox,
)


@pytest.fixture
def sandbox() -> ExperimentSandbox:
    return ExperimentSandbox()


def test_create_experiment(sandbox: ExperimentSandbox) -> None:
    exp = sandbox.create_experiment("exp1", "test hypothesis")
    assert isinstance(exp, Experiment)
    assert exp.name == "exp1"
    assert exp.status == "created"
    assert exp.created_at > 0


def test_create_with_config(sandbox: ExperimentSandbox) -> None:
    exp = sandbox.create_experiment("exp1", "hyp", config={"lr": 0.01})
    assert exp.config == {"lr": 0.01}


def test_start_experiment(sandbox: ExperimentSandbox) -> None:
    exp = sandbox.create_experiment("exp1", "hyp")
    started = sandbox.start(exp.exp_id)
    assert started.status == "running"


def test_start_nonexistent_raises(sandbox: ExperimentSandbox) -> None:
    with pytest.raises(KeyError):
        sandbox.start("nonexistent")


def test_record_result(sandbox: ExperimentSandbox) -> None:
    exp = sandbox.create_experiment("exp1", "hyp")
    sandbox.start(exp.exp_id)
    sandbox.record_result(exp.exp_id, {"accuracy": 0.95})
    assert sandbox.get_experiment(exp.exp_id).results == {"accuracy": 0.95}


def test_record_result_not_running_raises(sandbox: ExperimentSandbox) -> None:
    exp = sandbox.create_experiment("exp1", "hyp")
    with pytest.raises(ValueError):
        sandbox.record_result(exp.exp_id, {"accuracy": 0.5})


def test_complete_experiment(sandbox: ExperimentSandbox) -> None:
    exp = sandbox.create_experiment("exp1", "hyp")
    sandbox.start(exp.exp_id)
    completed = sandbox.complete(exp.exp_id)
    assert completed.status == "completed"


def test_fail_experiment(sandbox: ExperimentSandbox) -> None:
    exp = sandbox.create_experiment("exp1", "hyp")
    sandbox.start(exp.exp_id)
    failed = sandbox.fail(exp.exp_id, "out of memory")
    assert failed.status == "failed"
    assert failed.results["failure_reason"] == "out of memory"


def test_list_experiments(sandbox: ExperimentSandbox) -> None:
    sandbox.create_experiment("a", "h1")
    sandbox.create_experiment("b", "h2")
    assert len(sandbox.list_experiments()) == 2


def test_list_experiments_by_status(sandbox: ExperimentSandbox) -> None:
    e1 = sandbox.create_experiment("a", "h1")
    sandbox.create_experiment("b", "h2")
    sandbox.start(e1.exp_id)
    assert len(sandbox.list_experiments(status="running")) == 1
    assert len(sandbox.list_experiments(status="created")) == 1


def test_compare_experiments(sandbox: ExperimentSandbox) -> None:
    e1 = sandbox.create_experiment("a", "h1")
    e2 = sandbox.create_experiment("b", "h2")
    sandbox.start(e1.exp_id)
    sandbox.start(e2.exp_id)
    sandbox.record_result(e1.exp_id, {"score": 0.8})
    sandbox.record_result(e2.exp_id, {"score": 0.9})
    cmp = sandbox.compare([e1.exp_id, e2.exp_id])
    assert cmp["experiments"] == 2
    assert len(cmp["results"]) == 2


def test_get_best_experiment(sandbox: ExperimentSandbox) -> None:
    e1 = sandbox.create_experiment("a", "h1")
    e2 = sandbox.create_experiment("b", "h2")
    sandbox.start(e1.exp_id)
    sandbox.start(e2.exp_id)
    sandbox.record_result(e1.exp_id, {"score": 0.8})
    sandbox.record_result(e2.exp_id, {"score": 0.95})
    best = sandbox.get_best_experiment("score")
    assert best.exp_id == e2.exp_id


def test_get_best_experiment_no_results(sandbox: ExperimentSandbox) -> None:
    sandbox.create_experiment("a", "h1")
    assert sandbox.get_best_experiment("score") is None


def test_get_experiment_none(sandbox: ExperimentSandbox) -> None:
    assert sandbox.get_experiment("nonexistent") is None
