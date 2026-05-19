from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
Constraint: "[!!] REALIZED_SUBSTANCE"
Summary: 'Legacy authority-chain healing organ with explicit backend injection.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Gene Stitcher ≡ Module
# 内涵 ≝ {Gene, Stitcher}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, GeneStitcher)}
# 功能 ⊢ {Gene_Stitcher, Init_Gene, Validate_Stitcher}
# =============================================================================



import importlib
import logging
import os
from pathlib import Path
from typing import Protocol

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


class AuthorityMonitor(Protocol):
    @staticmethod
    def _check_broken_authority_chains() -> list[str]:
        """Return the broken authority-chain file paths."""


class CommitGateway(Protocol):
    def bulk_commit(self, commit_list: list[tuple[str, str]], reason: str) -> object:
        """Commit a batch of file updates."""


def _load_legacy_monitor() -> AuthorityMonitor | None:
    try:
        module = importlib.import_module("entropy_monitor")
    except ModuleNotFoundError:
        return None
    monitor = getattr(module, "Monitor", None)
    return monitor if monitor is not None else None


def _load_legacy_gateway(agent_id: str) -> CommitGateway | None:
    try:
        module = importlib.import_module("os_proxy.syscall_gateway")
    except ModuleNotFoundError:
        return None
    gateway_cls = getattr(module, "SyscallGateway", None)
    if gateway_cls is None:
        return None
    return gateway_cls(agent_id=agent_id)


class GeneStitcher(BaseMembrane):
    """Legacy organ for frontmatter repair over detected authority-chain breaks."""

    def __init__(
        self,
        agent_id: str = "@Sage",
        monitor: AuthorityMonitor | None = None,
        gateway: CommitGateway | None = None,
    ) -> None:
        super().__init__(metadata_path="organs/D-Genesis/organs/gene_stitcher.py")
        self.agent_id = agent_id
        self._monitor = monitor or _load_legacy_monitor()
        self._gateway = gateway or _load_legacy_gateway(agent_id)

    def _require_backends(self) -> tuple[AuthorityMonitor, CommitGateway]:
        if self._monitor is None or self._gateway is None:
            raise RuntimeError(
                "GeneStitcher requires monitor and gateway backends; inject them explicitly "
                "or restore the legacy entropy_monitor / os_proxy.syscall_gateway modules."
            )
        return self._monitor, self._gateway

    def heal_system(self, batch_size: int = 100) -> None:
        """Scan detected authority-chain breaks and stage healing commits."""
        monitor, gateway = self._require_backends()
        _log.info("🧬 [Gene Stitcher] 正在扫描全脉轮逻辑断链...")
        broken_files = monitor._check_broken_authority_chains()

        if not broken_files:
            _log.info("✅ [Gene Stitcher] 未发现逻辑断链，系统相干性良好。")
            return

        _log.info("🕵️ [Gene Stitcher] 发现 %s 处断链。启动批量缝合...", len(broken_files))
        batch = broken_files[:batch_size]
        commit_list: list[tuple[str, str]] = []

        for file_path in batch:
            fixed_content = self._generate_fixed_content(file_path)
            if fixed_content is None:
                continue
            project_root = Path(os.environ.get("BOS_ROOT", os.getcwd()))
            rel_path = os.path.relpath(file_path, project_root)
            commit_list.append((rel_path, fixed_content))

        if commit_list:
            result = gateway.bulk_commit(commit_list, "HEAL_LOGIC_BREAKS")
            _log.info("%s", result)

    def _generate_fixed_content(self, file_path: str) -> str | None:
        """Generate repaired frontmatter for a single broken file."""
        try:
            content = Path(file_path).read_text(encoding="utf-8")
        except OSError as exc:
            _log.warning("GeneStitcher failed to read %s: %s", file_path, exc)
            return None

        layer = "L4"
        if "00-Soul" in file_path:
            layer = "L0"
        elif "01-Mind" in file_path:
            layer = "L1"
        elif "02-Law" in file_path:
            layer = "L2"
        elif "Z-Microkernel/organs" in file_path:
            layer = "L3"

        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                body = parts[2]
                new_frontmatter = (
                    "---\n"
                    "Type: Legacy\n"
                    "Status: ACTIVE\n"
                    "Authority: 00-soul/01-genome/02-genesis.md\n"
                    f"Layer: {layer}\n"
                    "Constraint: '[!]'\n"
                    "---"
                )
                return new_frontmatter + body

        new_frontmatter = (
            "---\n"
            "Type: Legacy\n"
            "Status: ACTIVE\n"
            "Authority: 00-soul/01-genome/02-genesis.md\n"
            f"Layer: {layer}\n"
            "Constraint: '[!]'\n"
            "---\n"
        )
        return new_frontmatter + content


if __name__ == "__main__":
    stitcher = GeneStitcher()
    stitcher.heal_system()
