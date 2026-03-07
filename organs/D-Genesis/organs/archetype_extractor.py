import logging
import os
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

"""
---
Type: Organ
Status: ALPHA
Version: 1.0.0
Owner: '@Architect'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-16_archetype_library_axiom.md
Layer: L3
Constraint: "[!!] ARCHETYPE_EXTRACTION_AUTHENTIC"
Summary: '原型提取器 (ArchetypeExtractor)：负责从多元执行逻辑中蒸馏出通用的 Z-Spore 基因原型。'
---
"""

_log = logging.getLogger(__name__)

class ArchetypeExtractor(BaseMembrane):
    """原型提取引擎 - 系统的自我抽象与基因沉淀中心"""

    DISTILLATION_AXIOM = """
    [DISTILLATION_AXIOM]
    你作为 SharedBrain 的首席遗传学家，请分析以下多段异构代码，并从中“蒸馏”出一个通用的、抽象的代码原型（Archetype）。

    要求:
    1. 提取共同的逻辑模式。
    2. 命名必须符合 B-OS 的美学标准。
    3. 输出的代码必须具备高度的复用性，且符合 L3 层的抽象标准。

    输出必须仅包含 Python 代码，不含任何解释。
    """

    FIX_AXIOM = """
    [FIX_AXIOM]
    你作为 SharedBrain 的免疫修复专家。系统报告了一个异常。
    请分析 Trace 信息和源代码，生成一个精准的 Python 代码补丁。

    要求:
    1. 必须解决报错根源。
    2. 保持架构美学 Rule-A。
    3. 输出必须是符合合并器要求的 JSON 格式：{"added_functions": [], "modified_functions": {"func_name": "new_code_body"}}
    """

    def __init__(self):
        super().__init__(metadata_path="organs/D-Genesis/organs/archetype_extractor.py")

    def generate_fix_patch(
        self, error_context: str, source_code: str, gateway=None
    ) -> dict[str, Any]:
        """为报错的代码生成修复补丁"""
        if not gateway:
            try:
                from nucleus.Z_Microkernel.gateways.cognitive_gateway import Gateway

                gateway = Gateway
            except ImportError:
                return {"status": "error", "message": "Gateway unavailable"}

        _log.info("🔧 [Genesis] 正在分析故障并生成修复补丁...")
        prompt = f"{self.FIX_AXIOM}\n\nError Trace:\n{error_context}\n\nSource Code:\n{source_code}"

        response = gateway.call(prompt, iq_req=8.0, spec="immunologist")

        if response.get("status") == "success":
            try:
                import json

                # 尝试解析 LLM 返回的 JSON 补丁
                return json.loads(response["content"])
            except (json.JSONDecodeError, KeyError, ValueError):
                return {"status": "error", "message": "Invalid patch format from LLM"}
        return {"status": "error", "message": response.get("message")}

    def distill_archetype(self, sample_codes: list[str], component_name: str, gateway=None) -> str:
        """从多个代码样本中蒸馏原型。

        Args:
            sample_codes: 原始代码样本列表。不能为空。
            component_name: 组件名称。
            gateway: 可选的认知网关实例。

        Returns:
            蒸馏出的原型代码。

        Raises:
            ValueError: 如果 sample_codes 为空。
        """
        if not sample_codes:
            raise ValueError(f"sample_codes cannot be empty for component '{component_name}'")

        if not gateway:
            try:
                from cognitive_gateway import Gateway

                gateway = Gateway
            except ImportError:
                return "# [!] Gateway unavailable for distillation"

        _log.info("🧬 [Genesis] 正在为 {component_name} 执行基因蒸馏...")
        samples_combined = "\n---\n".join(sample_codes)
        prompt = f"{self.DISTILLATION_AXIOM}\n\nComponent: {component_name}\nSamples:\n{samples_combined}"

        seeds = ["nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-16_archetype_library_axiom.md"]
        response = gateway.call(prompt, iq_req=9.0, spec="geneticist", seed_node_ids=seeds)

        if response.get("status") == "success":
            return response["content"]
        return f"# [!] Distillation failed: {response.get('message')}"

    def commit_archetype(self, archetype_code: str, archetype_name: str) -> bool:
        """将蒸馏出的原型物理提交至 Z-Spore。

        Args:
            archetype_code: 原型代码文本。
            archetype_name: 原型逻辑名称。

        Returns:
            提交是否成功。
        """
        from pathlib import Path

        root = Path(os.environ.get("BOS_ROOT", "."))
        target_path = root / f"nucleus/Z-Spore/archetypes/cells/law_{archetype_name.lower()}.py"

        try:
            os.makedirs(target_path.parent, exist_ok=True)
            with open(target_path, "w", encoding="utf-8") as f:
                f.write(archetype_code)
            _log.info("✅ [Genesis] 新基因原型已入库: {target_path}")
            return True
        except OSError as e:
            _log.error("❌ [Genesis] 基因入库失败: %s", e, exc_info=True)
            return False

    def validate_internal_state(self) -> bool:
        """验证提取器内部状态。

        Returns:
            始终返回 True (基础实现)。
        """
        return True
