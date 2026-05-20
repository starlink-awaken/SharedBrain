# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path

_RUNTIME_PACKAGE = Path(__file__).resolve().parents[4] / "organs" / "D_Execution"
_runtime_package_str = str(_RUNTIME_PACKAGE)
if _runtime_package_str not in __path__:
    __path__.append(_runtime_package_str)
