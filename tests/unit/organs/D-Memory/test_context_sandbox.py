from __future__ import annotations

from pathlib import Path

import pytest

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
