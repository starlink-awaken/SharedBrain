"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import logging
import os
import sys

from entropy_monitor import Monitor
from os_proxy.syscall_gateway import SyscallGateway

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
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
Constraint: "[!!] REALIZED_SUBSTANCE"
---
"""

_log = logging.getLogger(__name__)
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]

# 导入内部器官
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
_log = logging.getLogger(__name__)



class GeneStitcher(BaseMembrane if BaseMembrane is not object else object):
    """[!!] B-OS 基因缝合器：物理执行大规模 Authority 链条修复与遗产消化"""

    def __init__(self, agent_id="@Sage"):
        if BaseMembrane is not object:
            super().__init__(metadata_path="organs/D-Genesis/organs/gene_stitcher.py")
        self.gateway = SyscallGateway(agent_id=agent_id)

    def heal_system(self, batch_size=100):
        """[!!] 扫描并修复系统的逻辑断链"""
        _log.info("🧬 [Gene Stitcher] 正在扫描全脉轮逻辑断链...")
        broken_files = Monitor._check_broken_authority_chains()

        if not broken_files:
            _log.info("✅ [Gene Stitcher] 未发现逻辑断链，系统相干性良好。")
            return

        _log.info("🕵️ [Gene Stitcher] 发现 {len(broken_files)} 处断链。启动批量缝合...")

        # 处理第一批
        batch = broken_files[:batch_size]
        commit_list = []

        for f_path in batch:
            fixed_content = self._generate_fixed_content(f_path)
            if fixed_content:
                # 转换为相对路径以符合网关规范
                rel_path = os.path.relpath(f_path, os.environ.get("BOS_ROOT", os.getcwd()))
                commit_list.append((rel_path, fixed_content))

        if commit_list:
            result = self.gateway.bulk_commit(commit_list, "HEAL_LOGIC_BREAKS")
            _log.info(result)

    def _generate_fixed_content(self, file_path):
        """[!] 为单个文件生成符合 V5.0 标准的修复内容"""
        try:
            with open(file_path, encoding="utf-8") as f:
                content = f.read()

            # 1. 提取或猜测层级
            layer = "L4"
            if "00-Soul" in file_path:
                layer = "L0"
            elif "01-Mind" in file_path:
                layer = "L1"
            elif "02-Law" in file_path:
                layer = "L2"
            elif "Z-Microkernel/organs" in file_path:
                layer = "L3"

            # 2. 构造标准的 Frontmatter
            # 如果已有 Frontmatter，尝试保留非冲突项
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    body = parts[2]
                    # 注入修复后的 Authority
                    new_fm = f"---\nType: Legacy\nStatus: ACTIVE\nAuthority: 00-soul/01-genome/02-genesis.md\nLayer: {layer}\nConstraint: '[!]'\n---"
                    return new_fm + body
            else:
                # 无 Frontmatter，全量包裹
                new_fm = f"---\nType: Legacy\nStatus: ACTIVE\nAuthority: 00-soul/01-genome/02-genesis.md\nLayer: {layer}\nConstraint: '[!]'\n---\n"
                return new_fm + content
        except (OSError, ValueError, AttributeError):
            return None
        return None


if __name__ == "__main__":
    stitcher = GeneStitcher()
    stitcher.heal_system()
