from __future__ import annotations

import importlib.util
import logging
import re
import sys
from pathlib import Path
from typing import Any

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for output_reshaper.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Output Reshaper ≡ Module
# 内涵 ≝ {Output, Reshaper}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, OutputReshaper)}
# 功能 ⊢ {Output_Reshaper, Init_Output, Validate_Reshaper}
# =============================================================================


# output_reshaper.py — thin shim, re-exports full core API + backward-compat Reshaper
_log = logging.getLogger(__name__)
_BOS_ROOT = Path(__file__).parent.parent.parent.parent
_core_file = _BOS_ROOT / "nucleus" / "Z-Microkernel" / "utilities" / "output_reshaper.py"


_BOS_ROOT = Path(__file__).parent.parent.parent.parent
_core_file = _BOS_ROOT / "nucleus" / "Z-Microkernel" / "utilities" / "output_reshaper.py"

# Load core module under unique key to bypass stale sys.modules cache
_CORE_KEY = "_output_reshaper_core"
if _CORE_KEY not in sys.modules:
    _spec = importlib.util.spec_from_file_location(_CORE_KEY, str(_core_file))
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules[_CORE_KEY] = _mod
    _spec.loader.exec_module(_mod)
else:
    _mod = sys.modules[_CORE_KEY]

# Re-export full core public API
Strategy = _mod.Strategy
ReshapeResult = _mod.ReshapeResult
PerformanceMetrics = _mod.PerformanceMetrics
OutputReshaper = _mod.OutputReshaper
estimate_tokens = _mod.estimate_tokens
TOKEN_THRESHOLD = _mod.TOKEN_THRESHOLD
TRUNCATE_THRESHOLD = _mod.TRUNCATE_THRESHOLD
MAX_OUTPUT_TOKENS = _mod.MAX_OUTPUT_TOKENS


try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):
    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""
        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"
        def initialize(self): self._status = "active"
        def shutdown(self): self._status = "inactive"
        def call(self, *a, **kw): return {}
        @property
        def status(self): return getattr(self, "_status", "inactive")
        @status.setter
        def status(self, v): self._status = v


class _LegacyReshaper(BaseMembrane):
    """Backward-compat wrapper: adapts old reshape(dict, cmd) API for tool_dispatcher."""

    MAX_TOKENS_ESTIMATE = 2000
    CHARS_PER_TOKEN = 4

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/output_reshaper.py")
        self.max_chars = self.MAX_TOKENS_ESTIMATE * self.CHARS_PER_TOKEN

    def reshape(self, response: dict[str, Any], cmd_executed: str) -> dict[str, Any]:
        data_str = str(response.get("data", ""))
        stderr_str = str(response.get("stderr", ""))

        if response.get("status") == "success" and len(data_str) < 1024 and not stderr_str:
            response["affordance"] = "Action completed successfully. Please proceed with your plan."
            return response

        response["data"] = self._truncate(data_str)
        response["stderr"] = self._truncate(stderr_str)

        affordance = []
        if "git" in cmd_executed:
            if "not a git repository" in stderr_str:
                affordance.append(
                    "This is not a git repository. Do you need to run 'git init' or 'cd' into the correct directory?"
                )
            elif "Merge conflict" in data_str or "Merge conflict" in stderr_str:
                affordance.append(
                    "There are merge conflicts. You must resolve the files marked with conflicts and then run 'git add'."
                )
        if "python" in cmd_executed or "pytest" in cmd_executed:
            if "ModuleNotFoundError" in stderr_str:
                m = re.search(r"ModuleNotFoundError: No module named '(.+)'", stderr_str)
                if m:
                    affordance.append(
                        f"Missing Python module: {m.group(1)}. Consider using 'pip install {m.group(1)}' or check PYTHONPATH."
                    )
            elif "SyntaxError" in stderr_str:
                affordance.append(
                    "SyntaxError detected. Look closely at the file and line number mentioned in the traceback. Did you forget a colon or parenthesis?"
                )
        if (
            "ls" in cmd_executed or "cat" in cmd_executed
        ) and "No such file or directory" in stderr_str:
            affordance.append(
                "File not found. Try using 'ls -la' to verify the current directory contents or check if you are in the correct working directory."
            )
        if response.get("status") == "error" and not affordance:
            if stderr_str:
                affordance.append(
                    "The command failed. Read the stderr carefully. If the error is complex, consider breaking down the task into smaller probing commands."
                )
            else:
                affordance.append(
                    "The command exited with an error code but no stderr. Check if the command requires specific flags or inputs."
                )

        response["affordance"] = (
            " | ".join(affordance)
            if affordance
            else "Action completed successfully. Please proceed with your plan."
        )
        return response

    def _truncate(self, text: str) -> str:
        if not text or len(text) <= self.max_chars:
            return text
        head_chars = int(self.max_chars * 0.15)
        tail_chars = int(self.max_chars * 0.25)
        head = text[:head_chars]
        tail = text[-tail_chars:]
        omitted = len(text) - (head_chars + tail_chars)
        return f"{head}\n\n... [COGNITIVE GUARDRAIL: Output truncated. {omitted} characters omitted for context safety] ...\n\n{tail}"


# Backward-compat singleton for tool_dispatcher
Reshaper = _LegacyReshaper()
