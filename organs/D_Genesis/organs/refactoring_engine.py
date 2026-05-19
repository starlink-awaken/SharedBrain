from __future__ import annotations

"""
---
Type: Organ
Status: ALPHA
Version: 1.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-06_genesis_toolkit_axiom.md
Layer: L3
Constraint: "[!!] REFACTORING_STRICT_TEMPLATES"
Summary: '重构引擎 (RefactoringEngine)：负责将遗留资产映射为当前的 L3 架构模式。'
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Genesis_Organ ≡ Evolution_Engine
# 内涵 ≝ {Evolve, Create, Transform}
# 外延 ≝ {g | g ∈ D-Genesis ∧ evolves(g, System)}
# 功能 ⊢ {EvolveSystem, CreateComponents, TransformStructure}
# =============================================================================
import logging
from typing import Any

from jinja2 import Template

_log = logging.getLogger(__name__)


class RefactoringEngine:
    """重构引擎 - 基因重组与架构对齐中心"""

    LOGIC_SURGERY_AXIOM = """
    [LOGIC_SURGERY_AXIOM]
    作为 SharedBrain 的基因工程师，你的任务是对以下遗留代码进行“逻辑手术”：
    1. 压缩冗余逻辑：合并功能相似的方法，消除无用的中间变量。
    2. 模式标准化：将逻辑适配为现代 Python 3.10+ 的最佳实践（类型提示、match-case等）。
    3. 接口对齐：确保输出的代码可以无缝嵌入 L3 Organ 模板。
    4. 严禁改变核心业务语义。

    输出必须仅包含重构后的 Python 代码，不含任何解释。
    """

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
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


class {{ class_name }}(BaseMembrane):
    def __init__(self) -> None:
        super().__init__(metadata_path="{{ metadata_path }}")

    def validate_internal_state(self) -> bool:
        return True

# --- Synthesized Logic Start ---
{{ legacy_code }}
# --- Synthesized Logic End ---
"""

    def __init__(self) -> None:
        self.templates = {"l3_organ": self.L3_ORGAN_TEMPLATE}

    def perform_surgery(self, legacy_code: str, gateway: object | None = None) -> str:
        """执行深度逻辑手术（调用 LLM）。

        Args:
            legacy_code: 原始代码。
            gateway: 可选的认知网关实例。

        Returns:
            经过逻辑手术重构后的代码。
        """
        if not gateway:
            try:
                from nucleus.Z_Microkernel.gateways.cognitive_gateway import Gateway

                gateway = Gateway
            except ImportError:
                _log.info("⚠️ [Refactor] Gateway 不可用，跳过逻辑手术，直接应用模板。")
                return legacy_code

        _log.info("🔪 [Refactor] 正在对代码执行深度逻辑手术...")
        prompt = f"{self.LOGIC_SURGERY_AXIOM}\n\nLegacy Code:\n{legacy_code}"

        # 智力插管：注入 Genesis 公理
        seeds = ["nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-06_genesis_toolkit_axiom.md"]
        response = gateway.call(prompt, iq_req=8.0, spec="engineer", seed_node_ids=seeds)

        if response.get("status") == "success":
            _log.info("✅ [Refactor] 逻辑手术完成。")
            return response["content"]
        else:
            _log.info("⚠️ [Refactor] 逻辑手术失败: {response.get('message')}")
            return legacy_code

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
            "legacy_code": legacy_code,
        }

        return tmpl.render(**render_data)

    def validate_internal_state(self) -> bool:
        """验证重构引擎内部状态。

        Returns:
            如果模板已加载则返回 True。
        """
        return len(self.templates) > 0
