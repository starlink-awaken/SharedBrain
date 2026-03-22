# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---
from __future__ import annotations

"""Auto-registration of D-Immunity runtime hooks into BaseMembrane."""


def initialize_runtime_hooks() -> bool:
    """Register D-Immunity runtime hooks into BaseMembrane.

    Call this at daemon startup or from ImmunityGuard.__init__.
    Returns True if registration succeeded.
    """
    try:
        from nucleus.Z_Microkernel.membrane.base_membrane import register_membrane_runtime_hook
        from organs.D_Immunity.organs.runtime_call_tracker import membrane_hook

        register_membrane_runtime_hook(membrane_hook)
        return True
    except ImportError:
        return False
