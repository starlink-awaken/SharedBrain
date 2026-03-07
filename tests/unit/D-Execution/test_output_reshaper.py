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
# Test Output Reshaper ≡ Test
# 内涵 ≝ {Test, Output, Reshaper}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestOutputReshaper)}
# 功能 ⊢ {Test_Output, Output_Reshaper, Reshaper_Init}
# =============================================================================

"""
D-Execution OutputReshaper 单元测试
"""

import sys
from pathlib import Path

# Setup paths
BOS_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Microkernel" / "core"))
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Microkernel" / "engine"))
sys.path.insert(0, str(BOS_ROOT / "organs" / "D-Execution" / "organs"))

import pytest
from output_reshaper import (
    OutputReshaper,
    ReshapeResult,
    Strategy,
    estimate_tokens,
)


class TestOutputReshaper:
    """测试 OutputReshaper"""

    def test_estimate_tokens(self):
        """测试 token 估算"""
        english = "Hello World " * 10
        tokens = estimate_tokens(english)
        assert tokens > 0
        assert tokens < len(english)

    def test_passthrough_short_output(self):
        """测试短输出直接透传"""
        reshaper = OutputReshaper()
        short_text = "Short output"
        result = reshaper.reshape(short_text)
        assert result.strategy_used == Strategy.PASSTHROUGH
        assert result.compressed_output == short_text
        assert result.confidence == 1.0

    def test_smart_truncate_long_output(self):
        """测试长输出智能截断"""
        reshaper = OutputReshaper()
        long_text = "Line " * 2000
        result = reshaper.reshape(long_text, force_strategy=Strategy.SMART_TRUNCATE)
        assert result.strategy_used == Strategy.SMART_TRUNCATE
        assert len(result.compressed_output) < len(long_text)


class TestReshapeResult:
    """测试 ReshapeResult 数据类"""

    def test_result_creation(self):
        """测试结果对象创建"""
        result = ReshapeResult(
            compressed_output="compressed",
            strategy_used=Strategy.PASSTHROUGH,
            confidence=0.95,
            original_tokens=1000,
            compressed_tokens=500,
        )
        assert result.compressed_output == "compressed"
        assert result.strategy_used == Strategy.PASSTHROUGH


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
