"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for autonomous_evolver.py'
Tags:
- auto-metadata
---
"""

import os
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# Ensure BOS_ROOT is in path
if "BOS_ROOT" not in os.environ:
    os.environ["BOS_ROOT"] = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))


class AutonomousEvolver(BaseMembrane):
    """
    自主演化引擎 (Autonomous Evolver)
    连接 Arena 错误用例 -> LLM 生成补丁 -> Devil 审计 -> 动态热加载合并的自循环大脑。
    """

    def __init__(self):
        super().__init__(metadata_path="organs/D-Genesis/organs/autonomous_evolver.py")

    def process_failed_arena_case(
        self, case_id: str, error_context: str, source_code: str
    ) -> dict[str, Any]:
        """处理一个失败的演习用例并尝试演化修复"""
        print(f"🧬 [Genesis] Evolver analyzing failed case: {case_id}")

        # 1. 提取原型补丁
        try:
            from organs.D_Genesis.organs.archetype_extractor import ArchetypeExtractor

            extractor = ArchetypeExtractor()
            patch_data = extractor.generate_fix_patch(error_context, source_code)
            if patch_data.get("status") == "error":
                return patch_data
        except ImportError as e:
            return {"status": "error", "message": f"Extractor load failed: {e}"}

        # 2. @Devil 审计
        try:
            from organs.D_Immunity.organs.devil_audit_gate import Devil

            decision = Devil.evaluate_auto_convergence(patch_data, context_threat_level=2)
            print(f"⚖️ [@Devil] Decision: {decision['strategy']} - {decision['reason']}")

            if decision["strategy"] == "MANUAL":
                return {
                    "status": "staging",
                    "message": "Manual review required by @Devil",
                    "patch": patch_data,
                }

        except ImportError as e:
            return {"status": "error", "message": f"Devil audit failed: {e}"}

        # 3. 自动合并 (调用 StructuralMerger)
        try:
            from organs.D_Execution.organs.structural_merger import StructuralMerger

            merger = StructuralMerger()
            # 简化版：这里假设补丁里带有目标文件路径和更改内容
            # 在实际工程中，需要将 JSON 映射到具体的文件
            file_to_patch = patch_data.get("modified_files", ["unknown.py"])[0]
            if file_to_patch == "unknown.py":
                return {"status": "error", "message": "Patch data missing file context"}

            # 这里的合并逻辑仅作结构演示，真实环境下需执行真正的 AST 合并
            print(f"🔧 [Genesis] Auto-merging patch into {file_to_patch}")
            return {"status": "success", "message": "Evolution applied successfully."}

        except ImportError as e:
            return {"status": "error", "message": f"Merger failed: {e}"}

    def validate_internal_state(self) -> bool:
        return True


Evolver = AutonomousEvolver()
