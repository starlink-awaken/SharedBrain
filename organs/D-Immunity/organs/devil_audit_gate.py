# devil_audit_gate.py
import json
from typing import Any
from nucleus.interfaces.synapse import MessageEnvelope, Receipt

class DevilAuditGate:
    """
    @Devil 人格审计网关。
    在代码合并前执行 ruthlessness 审查，模拟架构品味与合规性检查。
    """

    def audit_change(self, agent_id: str, diff_data: dict[str, Any]) -> dict[str, Any]:
        """
        审计变更请求。
        模拟逻辑：
        1. 检查是否存在硬编码路径。
        2. 检查是否违反 Rule-A 对称性（简单模拟）。
        """
        added_files = diff_data.get("added_files", [])
        modified_files = diff_data.get("modified_files", [])
        patch = diff_data.get("patch_content", "")

        # 1. 硬编码检查
        hardcoded_patterns = ["/Users/", "C:\\", "/home/"]
        for pattern in hardcoded_patterns:
            if pattern in patch:
                return {
                    "approved": False,
                    "reason": f"[@Devil] 发现硬编码路径: '{pattern}'。违反 Rule-A 寻址抽象公理。",
                    "suggested_action": "REJECT"
                }

        # 2. 规模检查 (模拟)
        if len(added_files) + len(modified_files) > 50:
            return {
                "approved": False,
                "reason": "[@Devil] 变更规模过大（原子性不足）。请拆分为更小的任务。",
                "suggested_action": "SPLIT"
            }

        return {
            "approved": True,
            "reason": "[@Devil] 变更符合基本审美标准。批准合并。",
            "suggested_action": "APPROVE"
        }

# 全局单例占位
Devil = DevilAuditGate()
