from __future__ import annotations

"""
---
Type: Service
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L3
Summary: "ContextSandbox stores large execution traces outside the active prompt window."
Authority: AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Context Sandbox ≡ Module
# 内涵 ≝ {Context, Sandbox}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ContextSandbox)}
# 功能 ⊢ {Context_Sandbox, Init_Context, Validate_Sandbox}
# =============================================================================



import hashlib
import logging
from pathlib import Path

from nucleus.Z_Spore.interfaces.memory_sovereignty import MemorySovereigntyContext

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "ContextSandbox requires BaseMembrane; refusing to degrade silently "
        "to an in-module stub."
    ) from exc


_log = logging.getLogger(__name__)


class ContextSandbox(BaseMembrane):
    """
    Context Sandbox: Manages large execution traces and artifacts outside the main LLM context.

    Implements the 'Context Mode' pattern: store the full data in a sandbox,
    and index snippets for the Agent to retrieve on-demand.
    """

    def __init__(self, sandbox_root: Path | None = None) -> None:
        super().__init__()
        if sandbox_root is None:
            from organs.D_Memory.organs.config import BosConfig

            sandbox_root = BosConfig.ROOT / ".runtime" / "sandbox"
        self.root = sandbox_root
        self.root.mkdir(parents=True, exist_ok=True)

    def store_trace(self, task_id: str, content: str) -> str:
        """
        Stores a large trace string and returns its unique sandbox handle.
        """
        file_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]
        filename = f"{task_id}_{file_hash}.trace"
        path = self.root / filename
        path.write_text(content, encoding="utf-8")
        _log.debug(f"Stored large trace in sandbox: {path}")
        return str(path)

    def get_snippet(
        self,
        handle: str,
        query: str,
        context_lines: int = 5,
        context: MemorySovereigntyContext | None = None,
    ) -> str:
        """
        Retrieves a snippet from a sandboxed file based on a simple keyword search.
        """
        path = Path(handle)
        if not path.exists():
            return f"Error: Sandbox file {handle} not found."
        if not self._is_artifact_visible(path, context):
            return "Error: Sandbox artifact is not visible to the current sovereignty context."

        try:
            lines = path.read_text(encoding="utf-8").splitlines()
            matches = []
            for i, line in enumerate(lines):
                if query.lower() in line.lower():
                    start = max(0, i - context_lines)
                    end = min(len(lines), i + context_lines + 1)
                    snippet = "\n".join(lines[start:end])
                    matches.append(f"--- Snippet around line {i + 1} ---\n{snippet}")

            if not matches:
                return f"No matches found for '{query}' in {path.name}"

            return "\n\n".join(matches[:3])  # Limit to top 3 matches
        except OSError as e:
            return f"Error reading sandbox: {e}"

    def list_artifacts(
        self,
        task_id: str,
        context: MemorySovereigntyContext | None = None,
    ) -> list[str]:
        if not self._is_task_visible(task_id, context):
            return []
        return [str(f) for f in self.root.glob(f"{task_id}_*")]

    def _is_artifact_visible(
        self,
        path: Path,
        context: MemorySovereigntyContext | None,
    ) -> bool:
        if context is None:
            return True
        return self._is_task_visible(self._extract_task_id(path), context)

    def _is_task_visible(
        self,
        task_id: str,
        context: MemorySovereigntyContext | None,
    ) -> bool:
        if context is None:
            return True
        if not task_id:
            return False
        return context.can_access(governance_scope=task_id)

    def _extract_task_id(self, path: Path) -> str:
        stem = path.stem
        if "_" not in stem:
            return ""
        return stem.rsplit("_", 1)[0]
