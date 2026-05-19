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
# Test Context Sandbox ≡ Test
# 内涵 ≝ {Test, Context, Sandbox}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestContextSandbox)}
# 功能 ⊢ {Test_Context, Context_Sandbox, Sandbox_Init}
# =============================================================================


from pathlib import Path

import pytest

from nucleus.Z_Spore.interfaces.memory_sovereignty import MemorySovereigntyContext
from organs.D_Memory.organs.services.context_sandbox import ContextSandbox


@pytest.fixture
def sandbox(tmp_path):
    return ContextSandbox(sandbox_root=tmp_path)


def test_sandbox_store_and_retrieve(sandbox):
    content = """Line 1
Line 2
ERROR: Database connection failed.
Line 4
Line 5
Success!
"""
    handle = sandbox.store_trace("task-123", content)
    assert Path(handle).exists()
    assert "task-123" in handle

    snippet = sandbox.get_snippet(handle, "ERROR", context_lines=1)
    assert "Database connection failed" in snippet
    assert "Line 2" in snippet
    assert "Line 4" in snippet
    assert "Success" not in snippet


def test_sandbox_list_artifacts(sandbox):
    sandbox.store_trace("task-A", "content A")
    sandbox.store_trace("task-A", "content A v2")
    sandbox.store_trace("task-B", "content B")

    artifacts = sandbox.list_artifacts("task-A")
    assert len(artifacts) == 2
    assert all("task-A" in a for a in artifacts)


def test_sandbox_get_snippet_denies_invisible_artifact(sandbox):
    handle = sandbox.store_trace("task-hidden", "secret line\nERROR: keep out\n")
    context = MemorySovereigntyContext(
        owner_id="role-visible",
        primary_scope="task-visible",
        task_id="task-visible",
        mount_summary={"governance_scopes": ["task-visible"]},
    )

    snippet = sandbox.get_snippet(handle, "ERROR", context=context)

    assert snippet == "Error: Sandbox artifact is not visible to the current sovereignty context."


def test_sandbox_list_artifacts_with_context_filters_to_visible_scope(sandbox):
    sandbox.store_trace("task-A", "content A")
    sandbox.store_trace("task-A", "content A v2")
    sandbox.store_trace("task-B", "content B")
    context = MemorySovereigntyContext(
        owner_id="role-visible",
        primary_scope="task-A",
        task_id="task-A",
        mount_summary={"governance_scopes": ["task-A"]},
    )

    visible_artifacts = sandbox.list_artifacts("task-A", context=context)
    hidden_artifacts = sandbox.list_artifacts("task-B", context=context)

    assert len(visible_artifacts) == 2
    assert hidden_artifacts == []
