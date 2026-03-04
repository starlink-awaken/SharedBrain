# devil_audit_gate.py
import json
from typing import Any
from nucleus.interfaces.synapse import MessageEnvelope, Receipt

class DevilAuditGate:
    """
    @Devil 人格审计网关。
    在代码合并前执行 ruthlessness 审查，模拟架构品味与合规性检查。
    """

    def evaluate_auto_convergence(self, diff_data: dict[str, Any], threat_level: int) -> dict[str, Any]:
        """
        评估是否可以执行“自动收敛”（无监督合并）。
        依据: Threat Level 和 变更范围。
        """
        modified_files = diff_data.get("modified_files", [])
        
        # 1. 物理防线检查：涉及核心层必须人工干预
        core_files = [f for f in modified_files if "nucleus/" in f or "Z-Spore" in f]
        if core_files:
            return {
                "strategy": "MANUAL",
                "reason": f"[@Devil] 变更涉及系统核心: {core_files}。禁止自动合并。",
                "target": "STAGING"
            }

        # 2. 威胁等级检查
        if threat_level >= 4:
            return {
                "strategy": "MANUAL",
                "reason": f"[@Devil] 当前环境威胁等级过高 (TL{threat_level})。代码演化需人类授权。",
                "target": "STAGING"
            }

        # 3. 默认允许自动闭环
        return {
            "strategy": "AUTO",
            "reason": "[@Devil] 变更位于功能域边缘，风险受控。执行自动收敛。",
            "target": "MASTER"
        }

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
