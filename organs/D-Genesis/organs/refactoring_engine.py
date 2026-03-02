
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
Status: ALPHA
Version: 1.0.0
Owner: '@Architect'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-06_genesis_toolkit_axiom.md
Layer: L3
Constraint: "[!!] REFACTORING_STRICT_TEMPLATES"
Summary: '重构引擎 (RefactoringEngine)：负责将遗留资产映射为当前的 L3 架构模式。'
---
"""
from typing import Any

from jinja2 import Template


class RefactoringEngine:
    """重构引擎 - 基因重组与架构对齐中心"""

    L3_ORGAN_TEMPLATE = """\"\"\"
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '{{ owner }}'
Authority: {{ authority|default('Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md') }}
Layer: L3
Constraint: "[!!] AUTO_SYNTHESIZED"
Summary: '{{ summary }}'
---
\"\"\"
from base_membrane import BaseMembrane

class {{ class_name }}(BaseMembrane):
    def __init__(self):
        super().__init__(metadata_path="{{ metadata_path }}")

    def validate_internal_state(self) -> bool:
        return True

# --- Legacy Logic Start ---
{{ legacy_code }}
# --- Legacy Logic End ---
"""

    def __init__(self):
        self.templates = {
            "l3_organ": self.L3_ORGAN_TEMPLATE
        }

    def apply_template(self, template_name: str, legacy_code: str, metadata: dict[str, Any]) -> str:
        """
        应用重构模板。

        Args:
            template_name: 模板名称
            legacy_code: 原始代码
            metadata: 渲染元数据

        Returns:
            重构后的代码
        """
        if template_name not in self.templates:
            raise ValueError(f"Unknown template: {template_name}")

        tmpl = Template(self.templates[template_name])

        # 填充缺省值
        render_data = {
            "owner": "@Prime",
            "summary": "Auto-synthesized from legacy asset",
            "class_name": "SynthesizedOrgan",
            "metadata_path": "organs/D-Genesis/organs/synthesized.py",
            **metadata,
            "legacy_code": legacy_code
        }

        return tmpl.render(**render_data)

    def validate_internal_state(self) -> bool:
        """验证重构引擎内部状态。

        Returns:
            如果模板已加载则返回 True。
        """
        return len(self.templates) > 0
