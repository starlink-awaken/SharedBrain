from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] DYNAMIC_CAPABILITY_MESH"
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Capability Matcher ≡ Module
# 内涵 ≝ {Capability, Match, Score}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ supports(m, CapabilityRegistry)}
# 功能 ⊢ {Match_Required, Score_Candidate, Decode_Candidate}
# =============================================================================

import fnmatch
import json
from collections.abc import Mapping, Sequence
from typing import Any, Protocol


class CapabilityRequest(Protocol):
    required_capabilities: list[str]
    preferred_capabilities: list[str]
    priority: int


def matches_required(agent_caps: Sequence[str], required: Sequence[str]) -> bool:
    for req in required:
        matched = False
        for cap in agent_caps:
            if fnmatch.fnmatch(req, cap) or fnmatch.fnmatch(cap, req):
                matched = True
                break
        if not matched:
            return False
    return True


def score_candidate(candidate: Mapping[str, Any], request: CapabilityRequest) -> float | None:
    caps = _decode_list(candidate["capabilities"])
    if not matches_required(caps, request.required_capabilities):
        return None

    max_concurrency = int(candidate["max_concurrency"])
    current_load = int(candidate["current_load"])
    load_factor = (max_concurrency - current_load) / max_concurrency
    if load_factor <= 0:
        return None

    score = load_factor * 100
    affinities = _decode_list(candidate["priority_affinity"])
    if request.priority in affinities:
        score += 50

    for pref in request.preferred_capabilities:
        if any(fnmatch.fnmatch(cap, pref) for cap in caps):
            score += 20

    return score


def _decode_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        return json.loads(value)
    return list(value)
