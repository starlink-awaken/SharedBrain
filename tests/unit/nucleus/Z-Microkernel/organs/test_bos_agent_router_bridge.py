from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Bos Agent Router Bridge ≡ Test
# 内涵 ≝ {Test, Bos, Agent, Router, Bridge}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosAgentRouterBridge)}
# 功能 ⊢ {Test_Bos, Bos_Agent, Agent_Init}
# =============================================================================



import json
import sys
import types
from pathlib import Path

import nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge as bridge

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_zspore_bridge_is_a_thin_reexport_shim() -> None:
    source = (PROJECT_ROOT / "nucleus/Z-Spore/engine/bos_agent_router_bridge.py").read_text(
        encoding="utf-8"
    )

    assert "sqlite3.connect" not in source
    assert "from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import *" in source


def test_run_epilogue_persists_lessons_via_memory_workspace_router(monkeypatch):
    observed = {}

    async def fake_call(uri, params=None):
        observed["uri"] = uri
        observed["params"] = params
        return {"status": "ok"}

    fake_router_module = types.ModuleType("nucleus.Z_Microkernel.organs.uri_router")
    fake_router_module.Router = types.SimpleNamespace(call=fake_call)
    monkeypatch.setitem(sys.modules, "nucleus.Z_Microkernel.organs.uri_router", fake_router_module)

    result = bridge.run_epilogue("worker-ep", "Prefer BOS URI over gateway coupling.")

    assert result is True
    assert observed["uri"] == "bos://memory/workspace/worker-ep/epilogue"
    assert observed["params"]["action"] == "write"
    assert observed["params"]["key"] == "bos://memory/workspace/worker-ep/epilogue"
    payload = json.loads(observed["params"]["value"])
    assert payload["worker_id"] == "worker-ep"
    assert payload["lessons_learned"] == "Prefer BOS URI over gateway coupling."
