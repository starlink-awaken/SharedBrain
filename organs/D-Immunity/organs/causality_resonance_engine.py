"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""


import json
import logging
import os
import re
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md
Layer: L3
Constraint: "[!!] CAUSALITY_KERNEL_PRIMITIVE"
---
"""
# 🌀 因果共振引擎 (Causality Resonance Engine)
# 职责:
#   1. verify_authority_chain(path) — 校验文件 frontmatter 的 Authority 溯源链是否合法。
#   2. emit_ripple(path, event)     — 将一次物理写操作广播为系统事件，写入事件日志。
# 层级: L3 (微内核原语)，仅供 SyscallGateway / CapabilityMesh / WorkerOrchestrator 调用。

_log = logging.getLogger(__name__)
_BOS_ROOT = Path(os.environ.get("BOS_ROOT", Path(__file__).resolve().parent.parent.parent))
_BOS_ROOT = Path(os.environ.get("BOS_ROOT", Path(__file__).resolve().parent.parent.parent))
_EVENT_DB_CANDIDATES = [
    _BOS_ROOT / "05-Memory" / "02-state" / "event_log.db",
    _BOS_ROOT / "07-memory" / "02-state" / "event_log.db",  # 旧路径兜底
]
_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)
_AUTHORITY_RE = re.compile(r"^Authority:\s*(.+)$", re.MULTILINE)

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane  # noqa: F811
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]


def _find_event_db() -> Path | None:
    for candidate in _EVENT_DB_CANDIDATES:
        if candidate.exists():
            return candidate
    # 尝试创建到第一个候选路径
    first = _EVENT_DB_CANDIDATES[0]
    try:
        first.parent.mkdir(parents=True, exist_ok=True)
        return first
    except OSError:
        return None


def _ensure_event_table(db_path: Path) -> None:
    try:
        with closing(sqlite3.connect(str(db_path))) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    source TEXT NOT NULL,
                    payload TEXT
                )
            """
            )
            conn.commit()
    except sqlite3.Error as e:
        _log.debug("_ensure_event_table failed: %s", e)


class _CausalityResonanceEngine(BaseMembrane):
    """
    [!!] 因果校验与共振广播。

    verify_authority_chain():
        解析 .md 文件的 frontmatter，检查 Authority 字段指向的文件是否存在，
        确保文件不是"孤岛"节点，满足物化公理 (Realized Substance)。

    emit_ripple():
        将物理写操作作为事件写入 SQLite 事件日志，
        形成可追溯的因果链（Causality Chain）。
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/causality_resonance_engine.py")

    def verify_authority_chain(self, file_path: str) -> tuple[bool, str]:
        """
        校验文件的 Authority 溯源链。

        规则:
        - 非 .md 文件直接通过（不做 frontmatter 校验）
        - .md 文件若无 frontmatter，通过（宽松模式）
        - frontmatter 中若无 Authority 字段，通过（允许自主权文件）
        - Authority 字段指向的路径必须在 BOS_ROOT 内存在

        Returns:
            (True, "OK") 或 (False, 错误原因)
        """
        path = Path(file_path)

        # 非 Markdown 文件跳过语义校验
        if path.suffix not in (".md", ".yaml", ".yml"):
            return True, "OK: non-markdown file"

        if not path.exists():
            return True, "OK: file not yet written (pre-check)"

        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except OSError as e:
            return False, f"IO_ERROR: cannot read {file_path}: {e}"

        match = _FRONTMATTER_RE.match(content)
        if not match:
            return True, "OK: no frontmatter"

        fm_text = match.group(1)
        auth_match = _AUTHORITY_RE.search(fm_text)
        if not auth_match:
            return True, "OK: no Authority field (self-sovereign)"

        authority_ref = auth_match.group(1).strip()

        # Authority 可以是 SELF 或 URL-like — 跳过
        if authority_ref.upper() in ("SELF", "N/A", "") or authority_ref.startswith("http"):
            return True, f"OK: Authority={authority_ref} (self-declared)"

        # 解析为物理路径
        authority_path = _BOS_ROOT / authority_ref
        if not authority_path.exists():
            return False, (
                f"AUTHORITY_CHAIN_BROKEN: '{file_path}' declares Authority='{authority_ref}' "
                f"but '{authority_path}' does not exist."
            )

        return True, f"OK: Authority chain valid → {authority_ref}"

    def emit_ripple(self, source_path: str, event_label: str) -> None:
        """
        向事件日志写入一条因果共振记录。
        失败时静默降级（不阻断主流程）。
        """
        db_path = _find_event_db()
        if db_path is None:
            return

        _ensure_event_table(db_path)

        payload = json.dumps(
            {
                "source": source_path,
                "label": event_label,
            },
            ensure_ascii=False,
        )

        try:
            with closing(sqlite3.connect(str(db_path))) as conn:
                conn.execute(
                    "INSERT INTO events (timestamp, event_type, source, payload) VALUES (?, ?, ?, ?)",
                    (datetime.now(UTC).isoformat(), "CRE_RIPPLE", source_path, payload),
                )
                conn.commit()
        except sqlite3.Error:
            pass  # 事件日志失败不阻断主流程

    # ------------------------------------------------------------------
    # P2 enhancements: chain depth verification, bulk audit, orphan scan
    # ------------------------------------------------------------------

    def verify_chain_depth(
        self, file_path: str, max_depth: int = 5
    ) -> tuple[bool, list[str]]:
        """Recursively follow the Authority chain up to max_depth levels.

        Returns (True, [chain_path1, chain_path2, ...]) if the full chain is valid.
        Returns (False, [..., broken_link]) if a link is missing/broken.
        Circular references are detected and treated as broken.
        """
        return self._verify_chain_depth_rec(file_path, max_depth, set())

    def _verify_chain_depth_rec(
        self, file_path: str, depth: int, visited: set[str]
    ) -> tuple[bool, list[str]]:
        """Internal recursive helper for verify_chain_depth."""
        # Step 1: Verify the authority chain for this node
        ok, _ = self.verify_authority_chain(file_path)
        if not ok:
            return False, [file_path, "BROKEN"]

        # Step 2: Parse frontmatter Authority field
        path = Path(file_path)
        if not path.exists() or path.suffix not in (".md", ".yaml", ".yml"):
            return True, [file_path]

        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return True, [file_path]

        match = _FRONTMATTER_RE.match(content)
        if not match:
            return True, [file_path]

        fm_text = match.group(1)
        auth_match = _AUTHORITY_RE.search(fm_text)

        # Step 3: No Authority field or self-declared → terminal valid node
        if not auth_match:
            return True, [file_path]

        authority_ref = auth_match.group(1).strip()
        if authority_ref.upper() in ("SELF", "N/A", "") or authority_ref.startswith("http"):
            return True, [file_path]

        # Step 4: Resolve to physical path
        authority_path = _BOS_ROOT / authority_ref
        auth_str = str(authority_path)

        # Step 5: Circular reference detection
        if auth_str in visited:
            return False, [file_path, "CIRCULAR"]

        # Step 6: Depth limit reached — treat chain as valid (conservative)
        if depth <= 0:
            return True, [file_path]

        # Step 7: Recurse
        visited.add(str(path.resolve()) if path.exists() else str(path))
        ok, chain = self._verify_chain_depth_rec(auth_str, depth - 1, visited)
        return ok, [file_path] + chain

    def audit_authority_chains(
        self, paths: list[str]
    ) -> dict[str, tuple[bool, str]]:
        """Bulk verify authority chains for multiple files.

        Returns dict mapping path → (ok, message).
        Uses verify_authority_chain() for each path.
        """
        return {path: self.verify_authority_chain(path) for path in paths}

    def scan_orphan_nodes(
        self, root_dir: str, patterns: list[str] | None = None
    ) -> list[str]:
        """Find .md files under root_dir with broken authority chains.

        patterns: optional glob patterns to filter (default: ["**/*.md"])
        Returns list of file paths with broken Authority chains.
        Silently skips files that cannot be read.
        """
        if patterns is None:
            patterns = ["**/*.md"]

        root = Path(root_dir)
        orphans: list[str] = []
        seen: set[str] = set()

        for pattern in patterns:
            for path in root.glob(pattern):
                path_str = str(path)
                if path_str in seen:
                    continue
                seen.add(path_str)
                try:
                    ok, _ = self.verify_authority_chain(path_str)
                    if not ok:
                        orphans.append(path_str)
                except (OSError, ValueError, AttributeError):
                    pass  # silently skip unreadable files

        return orphans


# 模块级单例，供 `from causality_resonance_engine import CRE` 使用
CRE = _CausalityResonanceEngine()


# 便捷函数：供模块级调用，与 archetype 接口保持一致
def verify_authority_chain(path: str) -> bool:
    return CRE.verify_authority_chain(path)


def emit_ripple(source_path: str, event_label: str) -> None:
    CRE.emit_ripple(source_path, event_label)


def verify_chain_depth(path: str, max_depth: int = 5) -> tuple[bool, list[str]]:
    return CRE.verify_chain_depth(path, max_depth)


def scan_orphan_nodes(root_dir: str, patterns: list[str] | None = None) -> list[str]:
    return CRE.scan_orphan_nodes(root_dir, patterns)
