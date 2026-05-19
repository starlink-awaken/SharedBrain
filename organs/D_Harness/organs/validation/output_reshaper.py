from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Owner: "@Prime"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
import re
from typing import Any

from nucleus.Z_Microkernel.utilities.output_reshaper import (
    MAX_OUTPUT_TOKENS as MAX_OUTPUT_TOKENS,
)
from nucleus.Z_Microkernel.utilities.output_reshaper import (
    TOKEN_THRESHOLD as TOKEN_THRESHOLD,
)
from nucleus.Z_Microkernel.utilities.output_reshaper import (
    TRUNCATE_THRESHOLD as TRUNCATE_THRESHOLD,
)
from nucleus.Z_Microkernel.utilities.output_reshaper import (
    OutputReshaper as OutputReshaper,
)
from nucleus.Z_Microkernel.utilities.output_reshaper import (
    PerformanceMetrics as PerformanceMetrics,
)
from nucleus.Z_Microkernel.utilities.output_reshaper import (
    ReshapeResult as ReshapeResult,
)
from nucleus.Z_Microkernel.utilities.output_reshaper import (
    Strategy as Strategy,
)
from nucleus.Z_Microkernel.utilities.output_reshaper import (
    estimate_tokens as estimate_tokens,
)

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
Authority: organs/D-Harness/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Output Reshaper ≡ Module
# 内涵 ≝ {Output, Reshaper}
# 外延 ≝ {e | e ∈ D-Harness ∧ implements(e, OutputReshaper)}
# 功能 ⊢ {Output_Reshaper, Init_Output, Validate_Reshaper}
# =============================================================================


# output_reshaper.py — thin shim, re-exports full core API + backward-compat Reshaper
_log = logging.getLogger(__name__)


try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self) -> None:
            self._status = "active"

        def shutdown(self) -> None:
            self._status = "inactive"

        def call(self, *a: object, **kw: object) -> dict[str, object]:
            return {}

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v: str) -> None:
            self._status = v


class _LegacyReshaper(BaseMembrane):
    """Backward-compat wrapper: adapts old reshape(dict, cmd) API for tool_dispatcher."""

    MAX_TOKENS_ESTIMATE = 2000
    CHARS_PER_TOKEN = 4

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Harness/organs/validation/output_reshaper.py")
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


_legacy_reshaper: _LegacyReshaper | None = None


def get_legacy_reshaper() -> _LegacyReshaper:
    """Return the backward-compatible reshaper, instantiating it lazily."""
    global _legacy_reshaper
    if _legacy_reshaper is None:
        _legacy_reshaper = _LegacyReshaper()
    return _legacy_reshaper


class _LazyLegacyReshaperProxy:
    """Compatibility proxy preserving the historic `Reshaper` export."""

    def __getattr__(self, name: str) -> object:
        return getattr(get_legacy_reshaper(), name)


# Backward-compat export for tool_dispatcher and tests
Reshaper = _LazyLegacyReshaperProxy()
