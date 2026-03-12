"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

from primordial_toolkit import Toolkit

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 3.4.1
Owner: '@Sage'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-16_archetype_library_axiom.md
Layer: L3
Constraint: "[!!] ARCHETYPE_AWARE_COMPILER"
---
"""
# 🧬 全息原型编译器 (Archetype-Aware Compiler - LC-03.4.1)
# 职责: 执行从 DNA -> Archetypes -> Live_Organs 的全链路物理分化，并支持异步认知批量处理(TSK-401)。

import logging

_log = logging.getLogger(__name__)
sys.path.append(str(Path(__file__).parent))

# 加载工具箱
sys.path.append(str(Path(__file__).parent))
_log = logging.getLogger(__name__)


class LifeCompiler(BaseMembrane):
    def __init__(self, workspace_root, agent_id="@Sage"):
        super().__init__()
        self.workspace = Path(workspace_root)
        self.agent_id = agent_id
        # 物理路径定位
        self.spore_dna = self.workspace / "Z-Spore/dna"
        self.archetypes = self.workspace / "Z-Spore/archetypes"
        self.l0_rules = self.workspace / "Z-Core/L0-Genome/rules"
        self.l1_rules = self.workspace / "Z-Core/L1-Intent/rules"
        self.l2_rules = self.workspace / "Z-Core/L2-Law/rules"
        Toolkit.set_root(workspace_root)

    def transcribe_genome(self):
        _log.info("🧬 [Compiler] 正在执行全息基因转录 (异步认知)...")
        self.l0_rules.mkdir(parents=True, exist_ok=True)
        for dna_file in self.spore_dna.glob("*.md"):
            content = dna_file.read_text(encoding="utf-8")
            Toolkit.write_hifi_node(
                f"Z-Core/L0-Genome/rules/{dna_file.name}", content, {}, defer_cognition=True
            )

    def express_intent(self):
        _log.info("🎯 [Compiler] 正在执行愿景表达...")
        Toolkit.write_hifi_node(
            "Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-bootstrap_vision.md",
            "# 🌟 原初愿景\n实现全息自洽。",
            {"Type": "Vision"},
            defer_cognition=True,
        )

    def legislate_laws(self):
        _log.info("⚖️ [Compiler] 正在执行原型分化 (Archetype Differentiation)...")
        self.l2_rules.mkdir(parents=True, exist_ok=True)

        if self.archetypes.exists():
            for root, _dirs, files in os.walk(self.archetypes):
                cat = Path(root).name
                if cat == "archetypes":
                    continue
                for f_name in files:
                    if not f_name.endswith(".md"):
                        continue

                    src_p = Path(root) / f_name
                    content = src_p.read_text(encoding="utf-8")

                    # 1. 参数注入 (Parameter Injection)
                    distilled_content = content.replace("{{BOS_ROOT}}", str(self.workspace))

                    # 2. 物理坐标生成
                    base_name = re.sub(r"^R[0-9]+-(ACT|HER|ARC)-[A-Z]{3}-.*?[0-9]+-", "", f_name)
                    if base_name == f_name:
                        base_name = f_name.split("-")[-1]
                    new_name = f"R2-ACT-SYS-{cat[:2].upper()}01-{base_name}"
                    rel_target = f"Z-Core/L2-Law/rules/{new_name}"

                    # 3. 高保真转录 (异步认知)
                    meta = {"Archetype_Source": str(src_p.relative_to(self.workspace))}
                    Toolkit.write_hifi_node(
                        rel_target, distilled_content, meta, defer_cognition=True
                    )
                    # _log.info("  └─ 已分化原型: {new_name}")

    def generate_portals(self):
        _log.info("🚪 [Compiler] 正在生成各层级 README 门户...")
        for p in ["Z-Core", "Z-Core/L0-Genome", "Z-Core/L1-Intent", "Z-Core/L2-Law"]:
            Toolkit.write_hifi_node(
                f"{p}/README.md",
                f"# {p.split('/')[-1]} Portal",
                {"Type": "Portal"},
                defer_cognition=True,
            )

    def differentiate_domain(self, domain_name):
        _log.info("🌱 [Compiler] 正在分化领域 D-{domain_name}...")
        rel_path = f"D-{domain_name}/organs/main_controller.py"
        code = f"""
# --- 🚀 B-OS 神经自动接驳块 (Auto-Ignition) ---
import sys, os
from pathlib import Path

_log = logging.getLogger(__name__)
def _auto_ignite():
    root = os.environ.get("BOS_ROOT", "{self.workspace}")
    paths = [os.path.join(root, "nucleus/Z-Microkernel/organs"), os.path.join(root, "organs/D-Genesis/organs")]
    for p in paths:
        if p not in sys.path: sys.path.append(p)
_auto_ignite()
# ----------------------------------------------

from base_membrane import BaseMembrane
from env_resolver import Config

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

_log = logging.getLogger(__name__)


class {domain_name.capitalize()}Controller(BaseMembrane):
    def __init__(self):
        super().__init__(metadata_path="{rel_path}")
        _log.info("✨ [Organ] {domain_name} Controller activated.")

    def validate_internal_state(self): return True

if __name__ == "__main__":
    ctrl = {domain_name.capitalize()}Controller()
"""
        Toolkit.write_hifi_node(
            rel_path, code, {"Type": "Organ", "Layer": "L4"}, defer_cognition=True
        )


def get_compiler(root):
    return LifeCompiler(root)
