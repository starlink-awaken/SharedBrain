"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import logging
import shutil
from pathlib import Path

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]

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
Type: Infrastructure
Status: ACTIVE
Version: 3.1.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
Constraint: "[!!] PRIMORDIAL_GENESIS"
## 🧬 细胞膜 (Membrane)
### 对外接口 (External Interfaces)
> **How to Interact**: 通过 compile_dna(dna_id, target) 接口对外提供功能域分化能力。
### 对内约束 (Internal Constraints)
> **How to Influence**: 强制要求分化产物必须包含主控器官且物理路径符合 ST01 标准。

---
"""
# 🧬 生命周期编译器 (Life Compiler - LC-03.1)

# 职责: 执行从 DNA (L0) -> 意图 (L1) -> 法则 (L2) -> 器官 (L4) 的全链路物理分化。
# 升级: 引入蓝图模板机制 (Blueprint-aware)

_log = logging.getLogger(__name__)

class LifeCompiler(BaseMembrane if BaseMembrane is not object else object):
    def __init__(self, workspace_root, agent_id="@Sage"):
        if BaseMembrane is not object:
            super().__init__(metadata_path="organs/D-Genesis/organs/life_compiler.py")
        self.workspace = Path(workspace_root)
        self.agent_id = agent_id
        # 物理路径定位
        self.spore_dna = self.workspace / "Z-Spore/dna"
        self.spore_templates = self.workspace / "Z-Spore/dna/templates"
        self.l0_rules = self.workspace / "Z-Core/L0-Genome/rules"
        self.l1_rules = self.workspace / "Z-Core/L1-Intent/rules"
        self.l2_rules = self.workspace / "Z-Core/L2-Law/rules"

    def transcribe_genome(self):
        """[Phase 1] 基因转录"""
        _log.info("🧬 [Compiler] 执行基因转录 (Transcription)...")
        self.l0_rules.mkdir(parents=True, exist_ok=True)
        # 仅复制 .md 文件到 rules，忽略目录
        for dna_file in self.spore_dna.glob("*.md"):
            shutil.copy(dna_file, self.l0_rules / dna_file.name)
            _log.info("  └─ 已注入基因片段: {dna_file.name}")

    def express_intent(self):
        """[Phase 2] 意图表达"""
        _log.info("🎯 [Compiler] 执行意图表达 (Expression L0 -> L1)...")
        self.l1_rules.mkdir(parents=True, exist_ok=True)
        target = self.l1_rules / "R1-ACT-SYS-VS01-bootstrap_vision.md"
        if not target.exists():
            content = """---
Type: Vision
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-01_prime_axiom.md
---
# 🌟 原初愿景 (Bootstrap Vision)
核心使命：减小 @Prime 的熵，实现 100% 闭环自治。
驱动公理：R0-ACT-SYS-AX01-01_prime_axiom
"""
            target.write_text(content, encoding="utf-8")
            _log.info("  └─ 已分化愿景: {target.name}")

    def legislate_laws(self):
        """[Phase 3] 法则立法：基于 Blueprint 模板分化 L2 宪法"""
        _log.info("⚖️ [Compiler] 执行法则立法 (Legislation L1 -> L2)...")
        self.l2_rules.mkdir(parents=True, exist_ok=True)

        # 优先使用模板
        if self.spore_templates.exists():
            for tp in self.spore_templates.glob("*.md"):
                new_name = f"R2-ACT-SYS-CT01-{tp.name.replace('_blueprint', '')}"
                shutil.copy(tp, self.l2_rules / new_name)
                _log.info("  └─ 已基于模板分化法典: {new_name}")

        # 兜底生成协议
        laws = ["access_control", "data_integrity"]
        for law in laws:
            target = self.l2_rules / f"R2-ACT-SYS-PT01-{law}_protocol.md"
            if not target.exists():
                target.write_text(f"# Protocol: {law}", encoding="utf-8")

    def differentiate_domain(self, domain_name):
        """[Phase 4] 领域分化"""
        _log.info("🌱 [Compiler] 执行领域分化 (Differentiation -> D-{domain_name})...")
        domain_root = self.workspace / f"D-{domain_name}"
        for sub in ["rules", "organs", "data"]:
            (domain_root / sub).mkdir(parents=True, exist_ok=True)
        self.incubate_organ(domain_name, "main_controller", f"{domain_name} 域的主控器官")

    def incubate_organ(self, domain, organ_name, purpose):
        path = self.workspace / f"D-{domain}/organs/{organ_name}.py"
        code = f"""# Differentiated by LifeCompiler\nclass {organ_name.capitalize()}: pass"""
        path.write_text(code, encoding="utf-8")


def get_compiler(root):
    return LifeCompiler(root)
