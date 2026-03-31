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
        module = importlib.import_module("organs.D_Harness.organs.validation.output_reshaper")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise ImportError("Unable to load compatibility seam for organs.D_Harness.organs.validation.output_reshaper") from exc

    export_names = getattr(module, "__all__", None)
    if export_names is None:
        export_names = [name for name in vars(module) if not name.startswith("_")]
    else:
        export_names = list(export_names)
    for compat_name in (
        "_LegacyReshaper",
        "_legacy_reshaper",
        "get_legacy_reshaper",
        "Reshaper",
    ):
        if compat_name in vars(module) and compat_name not in export_names:
            export_names.append(compat_name)
    exports = {name: getattr(module, name) for name in export_names}
    return exports, list(export_names)


_EXPORTS, __all__ = _load_exports()
globals().update(_EXPORTS)
