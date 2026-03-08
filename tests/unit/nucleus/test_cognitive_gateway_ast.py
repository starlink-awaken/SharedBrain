import pytest
import os
import sys
from pathlib import Path

# Ensure imports
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Microkernel/gateways"))

from cognitive_gateway import CognitiveGateway

def test_ast_symbol_retrieval(bos_sandbox):
    """验证认知网关能够通过 AST 检索代码符号"""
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
