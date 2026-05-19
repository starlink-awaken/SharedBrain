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
from pathlib import Path

from nucleus.Z_Microkernel.facades.path_resolver_facade import get_path_resolver
from nucleus.Z_Microkernel.gateways import get_spore_gateway
from organs.D_Genesis.organs.primordial_toolkit import Toolkit

# Canonical runtime source retained behind the microkernel gateway:
# from nucleus.Z_Spore.engine.env_resolver import Config

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Genesis_Organ ≡ Evolution_Engine
# 内涵 ≝ {Evolve, Create, Transform}
# 外延 ≝ {g | g ∈ D-Genesis ∧ evolves(g, System)}
# 功能 ⊢ {EvolveSystem, CreateComponents, TransformStructure}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.3.0
Owner: '@Sage'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-05_phagocytosis_protocol.md
Layer: L3
Constraint: "[!!] SEMANTIC_UPGRADE_SSOT"
---
"""
# 🦠 高保真吞噬细胞 (High-Fidelity Phagocyte - PG-01.3)
# 职责: 语义同化历史资产，强制执行结构化 Frontmatter 细胞膜，确保 SSOT 唯一真值。

_log = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]


class Phagocyte(BaseMembrane if BaseMembrane is not object else object):
    def __init__(self, agent_id: str = "@Sage") -> None:
        if BaseMembrane is not object:
            super().__init__(metadata_path="organs/D-Genesis/organs/phagocyte.py")
        self.agent_id = agent_id
        self._path_resolver = get_path_resolver()
        self._spore_gateway = get_spore_gateway()
        self.toolkit = Toolkit

    def _get_root(self) -> Path:
        config_cls = self._spore_gateway.config()
        if config_cls is not None:
            try:
                return Path(config_cls.get_root())
            except (AttributeError, OSError, RuntimeError, ValueError):
                _log.debug("⚠️ [Phagocyte] Spore Config unavailable; using path resolver fallback.")

        return Path(self._path_resolver.get_root())

    def ingest_legacy_dir(self, legacy_dir_rel: str) -> None:
        legacy_path = self._get_root() / legacy_dir_rel
        all_files = [f for f in legacy_path.rglob("*.md") if not f.name.endswith(".bak")]
        _log.info("🦠 [Phagocyte] 开始深度同化任务。资产总数: {len(all_files)}")
        for f in all_files:
            self.digest_file(f)

    def digest_file(self, file_path: Path) -> None:
        root = self._get_root()
        rel_to_root = str(file_path.relative_to(root))
        target_rel = rel_to_root.replace("Z-Core.bak/", "Z-Core/")
        root / target_rel

        # 解析元数据
        meta = self.toolkit.get_node_metadata(rel_to_root)
        source_content = file_path.read_text(encoding="utf-8")

        # 检查是否需要升级 (如果还没有结构化 Membrane)
        if "Membrane" in meta and "Protocol" in meta["Membrane"]:
            return

        _log.info("  🧠 [S-CPU] 正在重塑逻辑边界 (SSOT): {target_rel}")

        # 发起认知请求 (模拟同步返回高保真描述)
        # 实际生产中此处调用 Bus.think
        ext_desc = (
            f"提供 {file_path.name.split('_')[-1].replace('.md', '')} 的形式化逻辑与执行接口。"
        )
        int_desc = f"约束系统行为必须符合 {meta.get('Type', 'Law')} 级别的人格相干性判准。"

        # 构造高保真膜
        membrane_meta = {
            "Protocol": f"{meta.get('Type', 'Generic')}_Contract_v1",
            "Interfaces": [{"name": "execute_logic", "desc": ext_desc}],
            "Constraints": [
                {"trigger": "ON_ACCESS", "action": "validate_membrane", "desc": int_desc}
            ],
        }

        # 物理注入：使用 Toolkit.write_hifi_node 确保 SSOT
        self.toolkit.write_hifi_node(
            target_rel, source_content, {**meta, "Membrane": membrane_meta}
        )


Cell = Phagocyte()
