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
# Test Execution Synthesize Cli ≡ Test
# 内涵 ≝ {Test, Execution, Synthesize, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExecutionSynthesizeCli)}
# 功能 ⊢ {Test_Execution, Execution_Synthesize, Synthesize_Init}
# =============================================================================



import json
from unittest.mock import patch

from bin.bos_cli.main import main


def test_execution_synthesize_runs_batch_and_outputs_json(monkeypatch, capsys) -> None:
    from organs.D_Execution.organs import sub_agent_runner as sub_agent_runner_module
    from organs.D_Execution.organs import synthesis_engine as synthesis_engine_module

    observed: dict[str, object] = {}

    class FakeRunner:
        async def run_batch(self, tasks, context=None, allowed_keys=None):
            observed["tasks"] = tasks
            observed["context"] = context
            observed["allowed_keys"] = allowed_keys
            return [
                {"id": task["id"], "status": "success", "result": {"tool": task["tool_id"]}}
                for task in tasks
            ]

    class FakeEngine:
        async def synthesize(self, vision, results):
            observed["vision"] = vision
            observed["results"] = results
            return "Combined summary"

        def is_complete(self, results):
            return all(result["status"] == "success" for result in results)

    monkeypatch.setattr(sub_agent_runner_module, "SubAgentRunner", FakeRunner)
    monkeypatch.setattr(synthesis_engine_module, "SynthesisEngine", FakeEngine)

    tasks_json = json.dumps(
        [
            {"id": "task-1", "tool_id": "researcher", "action": "inspect", "params": {}},
            {"id": "task-2", "tool_id": "writer", "action": "draft", "params": {}},
        ]
    )
    context_json = json.dumps({"public": "ok", "secret": "nope"})

    with patch(
        "sys.argv",
        [
            "bos_cli",
            "execution",
            "synthesize",
            "--vision",
            "Draft the rollout",
            "--tasks-json",
            tasks_json,
            "--context-json",
            context_json,
            "--allowed-keys",
            "public",
            "--json",
        ],
    ):
        main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["vision"] == "Draft the rollout"
    assert payload["summary"] == "Combined summary"
    assert payload["complete"] is True
    assert observed["allowed_keys"] == ["public"]
    assert observed["context"] == {"public": "ok", "secret": "nope"}
    assert observed["vision"] == "Draft the rollout"
    assert len(observed["results"]) == 2
