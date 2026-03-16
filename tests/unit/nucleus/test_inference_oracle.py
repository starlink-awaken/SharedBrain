import pytest
from unittest.mock import MagicMock, patch
from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle

def test_inference_oracle_unification():
    """验证推理神谕是否能统一处理请求。"""
    # 准备 Mock
    mock_provider = MagicMock()
    mock_provider.complete.return_value = {"text": "Hello World", "usage": {"tokens": 10}}
    
    # 实例化 Oracle
    oracle = InferenceOracle()
    
    # 注册 Mock Provider
    oracle.register_provider("mock-llm", mock_provider)
    
    # 执行推理
    result = oracle.infer(
        prompt="Hi",
        provider_id="mock-llm",
        model="test-model"
    )
    
    # 验证响应格式统一
    assert result["status"] == "success"
    assert result["content"] == "Hello World"
    assert "usage" in result
    
    # 验证调用了正确的 Provider
    mock_provider.complete.assert_called_once()

def test_inference_oracle_singleton():
    """验证 InferenceOracle 是全局单例。"""
    o1 = InferenceOracle.get_instance()
    o2 = InferenceOracle.get_instance()
    assert o1 is o2
