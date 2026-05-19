# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

from organs.D_Execution.organs.engine.arena_protocol import ArenaReviewProtocol


def build_arena_engine() -> ArenaReviewProtocol:
    from bin.devtools.arena_engine import ArenaEngine

    return ArenaEngine(agent_id="Orchestrator-Master")
