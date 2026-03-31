# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

import importlib
from typing import Any


def _load_exports() -> tuple[dict[str, Any], list[str]]:
    try:
        module = importlib.import_module("organs.D_Continuity.organs.session.voice_session_particle_queue")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise ImportError("Unable to load compatibility seam for organs.D_Continuity.organs.session.voice_session_particle_queue") from exc

    export_names = getattr(module, "__all__", None)
    if export_names is None:
        export_names = [name for name in vars(module) if not name.startswith("_")]
    exports = {name: getattr(module, name) for name in export_names}
    return exports, list(export_names)


_EXPORTS, __all__ = _load_exports()
globals().update(_EXPORTS)
