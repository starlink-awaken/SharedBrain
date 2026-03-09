"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

import logging
import os
import re
import sys
from pathlib import Path

from archetype_distiller import Distiller

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.1
Owner: '@Sage'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-16_archetype_library_axiom.md
Layer: L3
Constraint: "[!!] AUTO_EVOLUTION_DAEMON"
---
"""
# 🧙 演化提纯守护进程 (Refinement Daemon - RD-01)
# 职责: 自动从生命周期复盘中识别高价值资产，并执行“逆转录”沉淀至原型库。

_log = logging.getLogger(__name__)
sys.path.append(os.path.join(os.environ.get("BOS_ROOT", "."), "Z-Spore/engine"))

# 注入路径
sys.path.append(os.path.join(os.environ.get("BOS_ROOT", "."), "Z-Spore/engine"))
_log = logging.getLogger(__name__)



class RefinementDaemon:
    def __init__(self):
        self.root = Path(os.environ.get("BOS_ROOT", "."))

    def run_auto_distill(self, task_report):
        """根据报告内容，决定是否执行萃取"""
        _log.info("\n🧙 [RefinementDaemon] 正在扫描复盘报告中的演化线索...")

        if "[🔥 ARCHE_CANDIDATE]" in str(task_report):
            match = re.search(r"path:([\w/\._-]+)\s+cat:(\w+)", str(task_report))
            if match:
                src_path, category = match.groups()
                _log.info("  ✨ 识别到进化候选者: {src_path} -> {category}")
                # 执行物理萃取
                Distiller.distill(src_path, category)
                return True

        _log.info("  └─ 本次循环未发现显著的通用演化资产。")
        return False


Daemon = RefinementDaemon()
