"""
---
Type: Model
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: D-Immunity/rules/system_integrity.md
Layer: L3
Constraint: "[!!] AUDIT_RESULT_IMMUTABLE"
Summary: '语法审计结果模型 - 存储语法检查的结果，包括有效性、错误信息和审计层级。'
---
"""
from dataclasses import dataclass


@dataclass
class AuditResult:
    """
    语法审计结果。
    
    属性：
        is_valid: bool - 语法是否有效
        error_msg: str - 错误信息，如果有效则为空字符串
        layer: str - 审计层级（例如 'syntax', 'semantic', 'policy'）
    """
    is_valid: bool
    error_msg: str
    layer: str

    def __str__(self) -> str:
        if self.is_valid:
            return f"✅ [{self.layer}] 语法有效"
        else:
            return f"❌ [{self.layer}] 语法错误: {self.error_msg}"


if __name__ == "__main__":
    # 测试数据类
    result1 = AuditResult(is_valid=True, error_msg="", layer="syntax")
    print(result1)
    result2 = AuditResult(is_valid=False, error_msg="缺少括号", layer="syntax")
    print(result2)
