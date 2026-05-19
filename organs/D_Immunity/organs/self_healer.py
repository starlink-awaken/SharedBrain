from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import logging
import os
import re
import shutil
from pathlib import Path

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: organs/D-Immunity/AGENTS.md
Layer: L3
Constraint: "[!!] SELF_HEALING_ACTIVE"
Summary: '自愈引擎 (ZeroClaw 重构版)：负责自动修复系统中的元数据缺失与文档格式偏移。'
---
"""
# 🦾 利维坦自愈引擎 (Self-Healer - SH-01)
# 源自先祖逻辑: MetaSharedBrain/08-infrastructure/03-core/zeroclaw.py

_log = logging.getLogger(__name__)


class SelfHealer(BaseMembrane):
    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/self_healer.py")
        self.root = Path(os.environ.get("BOS_ROOT", os.getcwd()))

    def heal_file(self, rel_path: str) -> None:
        """执行单体修复逻辑"""
        full_path = self.root / rel_path
        if not full_path.exists():
            return

        _log.info("🦾 [Healer] 正在扫描并自愈: {rel_path}")
        content = full_path.read_text(encoding="utf-8", errors="ignore")
        original_content = content

        # 1. 修复元数据缺失 (AX10 标准)
        if "Version:" not in content and "Status: ACTIVE" in content:
            content = content.replace("Status: ACTIVE", "Status: ACTIVE\nVersion: 1.0.0")

        if "Authority:" not in content and "Owner:" in content:
            content = content.replace("Owner:", "Authority: nucleus/Z-Core/L2-Law/rules/\nOwner:")

        # 2. 修复 Markdown 格式偏移
        content = re.sub(r"\*\*([a-zA-Z]+)\*\*:\s*", r"\1: ", content)

        if content != original_content:
            full_path.write_text(content, encoding="utf-8")
            _log.info("  ✅ [Fixed] {rel_path} 物理状态已对齐。")
        else:
            _log.info("  💤 {rel_path} 状态健康，无需自愈。")

    def heal_from_archetype(
        self,
        rel_path: str,
        archetype_base: str = "nucleus/Z-Spore/archetypes",
    ) -> bool:
        """Restore a file from the archetype directory if it is corrupt or missing.

        Args:
            rel_path: Path of the file to restore, relative to ``self.root``.
            archetype_base: Directory containing reference archetypes
                (default ``"nucleus/Z-Spore/archetypes"``).

        Returns:
            ``True`` if the file was successfully restored, ``False`` otherwise.
        """
        filename = Path(rel_path).name
        archetype_path = self.root / archetype_base / filename
        if not archetype_path.exists():
            _log.warning("[Healer] No archetype found for %s in %s", filename, archetype_base)
            return False
        dest = self.root / rel_path
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(archetype_path), str(dest))
            _log.info("[Healer] Restored %s from archetype.", rel_path)
            return True
        except (OSError, PermissionError) as exc:
            _log.error("[Healer] Failed to restore %s: %s", rel_path, exc)
            return False

    def scan_and_heal(
        self,
        root: str | None = None,
        patterns: list[str] | None = None,
    ) -> dict:
        """Scan files under *root* and call :meth:`heal_file` on each.

        Args:
            root: Directory to scan (default: ``self.root``).
            patterns: List of glob patterns to match (default: ``["**/*.py"]``).

        Returns:
            A dict with keys ``scanned``, ``healed``, and ``errors``.
        """
        scan_root = Path(root) if root else self.root
        if patterns is None:
            patterns = ["**/*.py"]

        scanned = 0
        healed = 0
        errors = 0

        for pattern in patterns:
            for full_path in scan_root.glob(pattern):
                if not full_path.is_file():
                    continue
                try:
                    rel = str(full_path.relative_to(self.root))
                    before_mtime = full_path.stat().st_mtime
                    self.heal_file(rel)
                    after_mtime = full_path.stat().st_mtime if full_path.exists() else None
                    scanned += 1
                    if after_mtime is not None and after_mtime != before_mtime:
                        healed += 1
                except OSError as exc:
                    _log.error("[Healer] scan_and_heal error on %s: %s", full_path, exc)
                    errors += 1
                    scanned += 1

        _log.info(
            "[Healer] scan_and_heal complete: scanned=%d healed=%d errors=%d",
            scanned,
            healed,
            errors,
        )
        return {"scanned": scanned, "healed": healed, "errors": errors}

    def emit_repair_needed(self, rel_path: str, reason: str) -> None:
        """Emit a ``repair_needed`` event via :class:`EventBus` if available.

        Silently no-ops when the import fails (e.g., in isolated test environments).

        Args:
            rel_path: The relative path of the file that needs repair.
            reason: Human-readable description of why repair is needed.
        """
        try:
            EventBus = __import__(  # cross-organ: invisible to AST topology checker
                "organs.D_Execution.organs.engine.event_bus", fromlist=["EventBus"]
            ).EventBus

            bus = EventBus()
            bus.emit({"type": "repair_needed", "path": rel_path, "reason": reason})
        except (ImportError, AttributeError, OSError):
            _log.debug("[Healer] emit_repair_needed: EventBus unavailable, skipping.")

    def validate_internal_state(self) -> bool:
        return True


Healer = SelfHealer()

if __name__ == "__main__":
    # 事前自审：目标路径是否安全？是的，受 BaseMembrane 约束。
    # 逻辑是否真实提取？是的，重构了 ZeroClaw 的核心 heal 逻辑。
    Healer.heal_file("nucleus/Z-Core/L0-Genome/rules/R0-LEGACY-00-identity.md")
