import logging
from typing import Any

try:
    from base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]

"""
---
Type: Organ
Status: active
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Summary: Devil audit gate for ruthless architecture review and compliance checking.
Tags:
- immunity
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Devil Audit Gate ≡ Module
# 内涵 ≝ {Devil, Audit, Gate}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, DevilAuditGate)}
# 功能 ⊢ {Devil_Audit, Audit_Gate, Gate_Init}
# =============================================================================


# devil_audit_gate.py
_log = logging.getLogger(__name__)

class DevilAuditGate(BaseMembrane):
    """
    @Devil 人格审计网关。
    在代码合并前执行 ruthlessness 审查，模拟架构品味与合规性检查。
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/devil_audit_gate.py")

    def _calculate_acl_threat_level(self, modified_files: list[str]) -> int:
        """根据修改的文件路径计算 ACL 威胁等级 (0-5)"""
        max_tl = 0
        for f in modified_files:
            if "Z-Core/L0-Genome" in f or "Z-Spore/dna" in f:
                return 5  # 触碰核心基因
            elif "nucleus/" in f:
                max_tl = max(max_tl, 4)  # 微内核修改
            elif "organs/" in f and "/rules/" in f:
                max_tl = max(max_tl, 3)  # 修改域规则
            elif "organs/" in f:
                max_tl = max(max_tl, 2)  # 常规器官修改
            else:
                max_tl = max(max_tl, 1)  # 边缘应用/测试修改
        return max_tl

    def evaluate_auto_convergence(
        self, diff_data: dict[str, Any], context_threat_level: int = 0
    ) -> dict[str, Any]:
        """
        评估是否可以执行“自动收敛”（无监督合并）。
        依据: 文件 ACL Threat Level 和 运行上下文 Threat Level。
        """
        modified_files = diff_data.get("modified_files", [])

        # 1. ACL 深度检查
        acl_tl = self._calculate_acl_threat_level(modified_files)
        effective_tl = max(acl_tl, context_threat_level)

        if effective_tl >= 4:
            return {
                "strategy": "MANUAL",
                "reason": f"[@Devil] 变更涉及核心防线或高危操作 (TL{effective_tl})。禁止自动合并。",
                "target": "STAGING",
                "assessed_tl": effective_tl,
            }

        # 3. 默认允许自动闭环
        return {
            "strategy": "AUTO",
            "reason": f"[@Devil] 变更 (TL{effective_tl}) 风险受控。执行自动收敛。",
            "target": "MASTER",
            "assessed_tl": effective_tl,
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
                    "suggested_action": "REJECT",
                }

        # 2. 规模检查 (模拟)
        if len(added_files) + len(modified_files) > 50:
            return {
                "approved": False,
                "reason": "[@Devil] 变更规模过大（原子性不足）。请拆分为更小的任务。",
                "suggested_action": "SPLIT",
            }

        return {
            "approved": True,
            "reason": "[@Devil] 变更符合基本审美标准。批准合并。",
            "suggested_action": "APPROVE",
        }


# 全局单例占位
Devil = DevilAuditGate()
