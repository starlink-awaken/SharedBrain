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

CROSS_ORGAN_DEEP_IMPORT_WAIVERS = frozenset()

INTERFACE_LAYER_PENETRATION_WAIVERS = frozenset()
