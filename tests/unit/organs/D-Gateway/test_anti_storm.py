import pytest
import asyncio
import time
from unittest.mock import MagicMock
from organs.D_Gateway.organs.federation_router import _CircuitBreaker

@pytest.mark.asyncio
async def test_circuit_breaker_states():
    """验证熔断器三态流转。"""
    cb = _CircuitBreaker(FAILURE_THRESHOLD=2, OPEN_DURATION_S=0.1)
    
    # 1. 初始状态: CLOSED
    assert cb.can_execute() is True
    
    # 2. 连续 2 次失败 -> 进入 OPEN
    cb.record_failure()
    assert cb.can_execute() is True # 还没到阈值
    cb.record_failure()
    assert cb.can_execute() is False # 已经 OPEN
    
    # 3. 等待冷却期 -> 进入 HALF-OPEN
    await asyncio.sleep(0.15)
    assert cb.can_execute() is True # 允许一次探测
    assert cb.can_execute() is False # 探测进行中，其他请求应被拦截
    
    # 4. 探测成功 -> 回到 CLOSED
    cb.record_success()
    assert cb.can_execute() is True

def test_rate_limiter_stub():
    """验证限流器（目前应不存在，预期失败）。"""
    from organs.D_Gateway.organs.federation_router import TokenBucket
    limiter = TokenBucket(capacity=2, fill_rate=1)
    
    assert limiter.consume() is True
    assert limiter.consume() is True
    assert limiter.consume() is False # 桶空了
