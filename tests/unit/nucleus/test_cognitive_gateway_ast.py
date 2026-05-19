from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Cognitive Gateway Ast ≡ Test
# 内涵 ≝ {Test, Cognitive, Gateway, Ast}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCognitiveGatewayAst)}
# 功能 ⊢ {Test_Cognitive, Cognitive_Gateway, Gateway_Init}
# =============================================================================


import os

import pytest

from organs.D_Execution.organs.engine import cognitive_gateway as cognitive_gateway_module
from organs.D_Execution.organs.engine.cognitive_gateway import CognitiveGateway


def test_ast_symbol_retrieval(bos_sandbox):
    """验证认知网关能够通过 AST 检索代码符号"""
    os.environ["BOS_ROOT"] = str(bos_sandbox)
    cognitive_gateway_module._PROJECT_ROOT = str(bos_sandbox)
    gateway = CognitiveGateway()

    # 在沙盒中创建一个模拟代码文件
    nucleus_dir = bos_sandbox / "nucleus"
    nucleus_dir.mkdir(exist_ok=True)
    mock_file = nucleus_dir / "mock_organ.py"
    mock_file.write_text('''
class UltraSecretScanner:
    """这是一个用于测试的模拟类"""
    def scan_reality(self):
        return "Reality scanned"

def global_utility_function():
    return 42
''')

    # 测试检索类
    prompt = "Tell me about class UltraSecretScanner"
    context = gateway._retrieve_from_code(prompt)
    assert context is not None
    assert "UltraSecretScanner" in context
    assert "Reality scanned" in context
    assert "mock_organ.py" in context

    # 测试检索函数
    prompt2 = "How does def global_utility_function work?"
    context2 = gateway._retrieve_from_code(prompt2)
    assert context2 is not None
    assert "global_utility_function" in context2
    assert "42" in context2


if __name__ == "__main__":
    pytest.main([__file__])
