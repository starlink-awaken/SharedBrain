# ---
# domain: shared-brain-bos
# layer: tests
# status: active
# ---
from __future__ import annotations

# Phase A architecture guardrails freeze the *currently reviewed* legacy debt so
# new violations fail fast while historical issues remain explicit and auditable.
# Only add entries here for pre-existing violations that have been reviewed and
# intentionally tracked; remove entries as debt is fixed.

KERNEL_TO_ORGAN_IMPORT_WAIVERS = frozenset()

CROSS_ORGAN_DEEP_IMPORT_WAIVERS = frozenset({
    # TD-023 remediation: D-Immunity intent_auditor needs LLM provider from D-Execution
    # TODO: Decouple via interface/super-layer to eliminate cross-organ dependency
    ("organs/D-Immunity/organs/intent_auditor.py", "organs.D_Execution.organs.llm.provider"),
    ("organs/D-Immunity/organs/intent_auditor.py", "organs.D_Execution.organs.llm.provider_factory"),
})

INTERFACE_LAYER_PENETRATION_WAIVERS = frozenset()
