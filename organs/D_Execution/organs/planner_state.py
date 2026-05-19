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
# Planner State ≡ Module
# 内涵 ≝ {Planner, State}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PlannerState)}
# 功能 ⊢ {Planner_State, Init_Planner, Validate_State}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: experimental
# ---
"""Cross-session state persistence for autonomous_planner.

Follows tracker.py pattern: JSON state file + SHA256 checksums + atomic writes.
"""

import hashlib
import json
import logging
import os
import uuid
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

_log = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STATE_DIR = PROJECT_ROOT / "data" / "planning_results"
STATE_FILE = STATE_DIR / "planner_state.json"


@dataclass
class StepCheckpoint:
    step_name: str
    status: str  # pending | running | passed | failed
    started_at: str | None = None
    completed_at: str | None = None
    error_message: str | None = None
    result_checksum: str | None = None


@dataclass
class PipelineState:
    pipeline_id: str
    goal: str
    steps: list = field(default_factory=list)
    current_step_index: int = 0
    started_at: str = ""
    updated_at: str = ""
    checksum: str = ""

    def compute_checksum(self) -> str:
        d = asdict(self)
        d.pop("checksum", None)
        content = json.dumps(d, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(content.encode()).hexdigest()[:16]


def _atomic_write(path: Path, content: str) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(str(tmp), str(path))


def _load_state() -> PipelineState | None:
    if not STATE_FILE.exists():
        return None
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        steps = []
        for s in data.get("steps", []):
            if isinstance(s, dict):
                steps.append(StepCheckpoint(
                    step_name=s.get("step_name", ""),
                    status=s.get("status", "pending"),
                    started_at=s.get("started_at"),
                    completed_at=s.get("completed_at"),
                    error_message=s.get("error_message"),
                    result_checksum=s.get("result_checksum"),
                ))
        state = PipelineState(
            pipeline_id=data.get("pipeline_id", ""),
            goal=data.get("goal", ""),
            steps=steps,
            current_step_index=data.get("current_step_index", 0),
            started_at=data.get("started_at", ""),
            updated_at=data.get("updated_at", ""),
            checksum=data.get("checksum", ""),
        )
        stored = data.get("checksum", "")
        if stored and state.compute_checksum() != stored:
            _log.warning("State checksum mismatch — ignoring corrupted state")
            return None
        return state
    except (json.JSONDecodeError, KeyError, TypeError):
        return None


def _save_state(state: PipelineState) -> None:
    state.updated_at = datetime.now(UTC).isoformat()
    state.checksum = state.compute_checksum()
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    content = json.dumps(asdict(state), ensure_ascii=False, indent=2)
    _atomic_write(STATE_FILE, content)


def save_pipeline_state(goal: str, steps: list[str]) -> PipelineState:
    pipeline_id = str(uuid.uuid4())[:8]
    now = datetime.now(UTC).isoformat()
    step_checkpoints = [StepCheckpoint(step_name=sn, status="pending") for sn in steps]
    state = PipelineState(
        pipeline_id=pipeline_id, goal=goal, steps=step_checkpoints,
        started_at=now, updated_at=now,
    )
    _save_state(state)
    return state


def checkpoint_step(state: PipelineState, step_name: str, status: str, error: str | None = None) -> PipelineState:
    now = datetime.now(UTC).isoformat()
    for cp in state.steps:
        if cp.step_name == step_name:
            cp.status = status
            cp.completed_at = now
            if error:
                cp.error_message = error
            break
    state.current_step_index = next(
        (i for i, cp in enumerate(state.steps) if cp.status == "pending"),
        len(state.steps),
    )
    _save_state(state)
    return state


def get_resume_state(goal: str, requested_steps: list[str]) -> tuple[list[str], PipelineState | None]:
    state = _load_state()
    if state is None:
        return requested_steps, None
    saved_steps = [cp.step_name for cp in state.steps]
    if state.goal != goal or saved_steps != requested_steps:
        return requested_steps, None
    passed = {cp.step_name for cp in state.steps if cp.status == "passed"}
    remaining = [sn for sn in requested_steps if sn not in passed]
    if len(remaining) == len(requested_steps):
        return requested_steps, None
    state.current_step_index = len(passed)
    _save_state(state)
    return remaining, state


def clear_state() -> None:
    try:
        STATE_FILE.unlink(missing_ok=True)
    except OSError:
        pass
