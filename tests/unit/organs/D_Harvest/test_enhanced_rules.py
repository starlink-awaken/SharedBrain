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
# Test Enhanced Rules ≡ Test
# 内涵 ≝ {Test, Enhanced, Rules}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestEnhancedRules)}
# 功能 ⊢ {Test_Enhanced, Enhanced_Rules, Rules_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
"""
扩展质量规则单元测试

测试新的多维度质量评分系统:
- SourceCredibilityRule: 来源可信度
- ContentCompletenessRule: 内容完整性
- UsageFrequencyRule: 使用频率
- FreshnessRule: 时效性
- ReferenceQualityRule: 引用质量
"""


import pytest

try:
    from organs.D_Harvest.extractors.base import StructuredKnowledge
    from organs.D_Harvest.quality.enhanced_rules import (
        ContentCompletenessRule,
        EnhancedQualityGate,
        FreshnessRule,
        ReferenceQualityRule,
        SourceCredibilityRule,
        UsageFrequencyRule,
        UsageTracker,
        create_enhanced_rules,
    )
    HAS_RULES = True
except ImportError:
    HAS_RULES = False

pytestmark = pytest.mark.skipif(not HAS_RULES, reason="Enhanced quality rules not available")


@pytest.fixture
def sample_knowledge():
    """创建示例知识对象"""
    return StructuredKnowledge(
        title="Python Async/Await Tutorial",
        body="""
# Python Async/Await

This is a comprehensive guide to Python's async/await syntax.

## Code Example

```python
import asyncio

async def fetch_data():
    await asyncio.sleep(1)
    return "data"

async def main():
    result = await fetch_data()
    print(result)

asyncio.run(main())
```

For more information, see [Python docs](https://docs.python.org/3/library/asyncio.html)
and [Real Python guide](https://realpython.com/async-python).

References:
- https://docs.python.org
- https://developer.mozilla.org
""",
        uri="https://example.com/python-async",
        metadata={
            "source": "Technical Blog",
            "timestamp": "2024-01-01T00:00:00Z",
            "type": "tutorial",
        },
    )


class TestSourceCredibilityRule:
    """测试来源可信度规则"""

    @pytest.mark.asyncio
    async def test_trusted_source_high_score(self):
        """测试可信来源获得高分"""
        rule = SourceCredibilityRule()

        knowledge = StructuredKnowledge(
            title="Test",
            body="Content",
            uri="https://docs.python.org/test",
            metadata={"source": "Official Docs"},
        )

        score = await rule.evaluate(knowledge)
        assert score == 0.5

    @pytest.mark.asyncio
    async def test_medium_source_medium_score(self):
        """测试中等可信来源获得中等分"""
        rule = SourceCredibilityRule()

        knowledge = StructuredKnowledge(
            title="Test",
            body="Content",
            uri="https://github.com/user/repo",
            metadata={"source": "GitHub"},
        )

        score = await rule.evaluate(knowledge)
        assert score == 0.3

    @pytest.mark.asyncio
    async def test_unknown_source_low_score(self):
        """测试未知来源获得低分"""
        rule = SourceCredibilityRule()

        knowledge = StructuredKnowledge(
            title="Test",
            body="Content",
            uri="https://random-site.xyz/article",
            metadata={"source": "Blog"},
        )

        score = await rule.evaluate(knowledge)
        assert score == 0.1


class TestContentCompletenessRule:
    """测试内容完整性规则"""

    @pytest.mark.asyncio
    async def test_complete_content_high_score(self, sample_knowledge):
        """测试完整内容获得高分"""
        rule = ContentCompletenessRule()

        score = await rule.evaluate(sample_knowledge)
        assert score > 0.3  # 应该有不错的分数

    @pytest.mark.asyncio
    async def test_minimal_content_low_score(self):
        """测试最少内容获得低分"""
        rule = ContentCompletenessRule()

        knowledge = StructuredKnowledge(
            title="Hi",  # 短标题
            body="Short content.",  # 短内容
            uri="test://minimal",
            metadata={},
        )

        score = await rule.evaluate(knowledge)
        assert score < 0.2

    @pytest.mark.asyncio
    async def test_content_with_code_examples(self):
        """测试带代码示例的内容"""
        rule = ContentCompletenessRule()

        knowledge = StructuredKnowledge(
            title="Python Guide",
            body="This is a guide with code:\n```python\nprint('hello')\n```",
            uri="test://code-example",
            metadata={},
        )

        score = await rule.evaluate(knowledge)
        assert score > 0.1


class TestUsageTracker:
    """测试使用频率跟踪器"""

    def test_record_access(self):
        """测试记录访问"""
        tracker = UsageTracker()
        uri = "test://docs/knowledge/1"

        tracker.record_access(uri, "view")
        tracker.record_access(uri, "view")

        stats = tracker.get_stats(uri)
        assert stats is not None
        assert stats.access_count == 2

    def test_calculate_usage_score(self):
        """测试使用频率分数计算"""
        tracker = UsageTracker()
        uri = "test://docs/knowledge/1"

        # 多次访问
        for _ in range(10):
            tracker.record_access(uri, "view")

        score = tracker.calculate_usage_score(uri)
        assert score > 0

    def test_search_match_tracking(self):
        """测试搜索匹配跟踪"""
        tracker = UsageTracker()
        uri = "test://docs/knowledge/1"

        tracker.record_access(uri, "search")
        tracker.record_access(uri, "search")

        stats = tracker.get_stats(uri)
        assert stats.search_matches == 2

    def test_feedback_tracking(self):
        """测试反馈跟踪"""
        tracker = UsageTracker()
        uri = "test://docs/knowledge/1"

        tracker.record_feedback(uri, positive=True)
        tracker.record_feedback(uri, positive=True)
        tracker.record_feedback(uri, positive=False)

        stats = tracker.get_stats(uri)
        assert stats.feedback_positive == 2
        assert stats.feedback_negative == 1


class TestUsageFrequencyRule:
    """测试使用频率规则"""

    @pytest.mark.asyncio
    async def test_frequent_usage_high_score(self):
        """测试频繁使用获得高分"""
        tracker = UsageTracker()
        uri = "test://docs/knowledge/frequently-used"

        # 模拟频繁使用
        for _ in range(20):
            tracker.record_access(uri, "view")
            tracker.record_feedback(uri, positive=True)

        rule = UsageFrequencyRule(usage_tracker=tracker)

        knowledge = StructuredKnowledge(
            title="Popular Knowledge",
            body="Content",
            uri=uri,
            metadata={},
        )

        score = await rule.evaluate(knowledge)
        assert score > 0.2

    @pytest.mark.asyncio
    async def test_no_usage_low_score(self):
        """测试无使用记录获得低分"""
        tracker = UsageTracker()
        rule = UsageFrequencyRule(usage_tracker=tracker)

        knowledge = StructuredKnowledge(
            title="New Knowledge",
            body="Content",
            uri="test://never-used",
            metadata={},
        )

        score = await rule.evaluate(knowledge)
        assert score == 0.0


class TestFreshnessRule:
    """测试时效性规则"""

    @pytest.mark.asyncio
    async def test_recent_content_high_score(self):
        """测试最近内容获得高分"""
        rule = FreshnessRule()

        # 创建最近的知识
        from datetime import UTC, datetime, timedelta

        recent_time = (datetime.now(UTC) - timedelta(days=10)).isoformat()

        knowledge = StructuredKnowledge(
            title="Recent Tutorial",
            body="Content",
            uri="test://recent",
            metadata={"timestamp": recent_time, "type": "tutorial"},
        )

        score = await rule.evaluate(knowledge)
        assert score > 0.2  # 最近内容应该得分不错

    @pytest.mark.asyncio
    async def test_old_content_lower_score(self):
        """测试旧内容获得较低分"""
        rule = FreshnessRule()

        from datetime import UTC, datetime, timedelta

        old_time = (datetime.now(UTC) - timedelta(days=500)).isoformat()

        knowledge = StructuredKnowledge(
            title="Old Tutorial",
            body="Content",
            uri="test://old",
            metadata={"timestamp": old_time, "type": "tutorial"},
        )

        score = await rule.evaluate(knowledge)
        assert score < 0.15  # 旧内容分数较低


class TestReferenceQualityRule:
    """测试引用质量规则"""

    @pytest.mark.asyncio
    async def test_quality_references_high_score(self, sample_knowledge):
        """测试高质量引用获得高分"""
        rule = ReferenceQualityRule()

        score = await rule.evaluate(sample_knowledge)
        assert score > 0.1  # 应该有分数，因为有链接

    @pytest.mark.asyncio
    async def test_no_references_low_score(self):
        """测试无引用获得低分"""
        rule = ReferenceQualityRule()

        knowledge = StructuredKnowledge(
            title="No References",
            body="Content with no links or references.",
            uri="test://no-refs",
            metadata={},
        )

        score = await rule.evaluate(knowledge)
        assert score < 0.1


class TestEnhancedQualityGate:
    """测试增强质量门控"""

    @pytest.mark.asyncio
    async def test_comprehensive_evaluation(self, sample_knowledge):
        """测试综合评估"""
        tracker = UsageTracker()

        gate = EnhancedQualityGate(usage_tracker=tracker)

        # 模拟一些使用
        tracker.record_access(sample_knowledge.uri, "view")
        tracker.record_feedback(sample_knowledge.uri, positive=True)

        scores = await gate.evaluate(sample_knowledge)

        # 验证返回结构
        assert "total" in scores
        assert "passed" in scores
        assert "source_credibility" in scores
        assert "content_completeness" in scores
        assert "usage_frequency" in scores
        assert "freshness" in scores
        assert "reference_quality" in scores

        # 验证分数范围
        for key, value in scores.items():
            if key not in ("passed",):
                assert 0.0 <= value <= 1.0

    @pytest.mark.asyncio
    async def test_custom_weights(self):
        """测试自定义权重"""
        gate = EnhancedQualityGate(
            weights={
                "source_credibility": 0.5,  # 更重视来源
                "content_completeness": 0.3,
                "usage_frequency": 0.1,
                "freshness": 0.05,
                "reference_quality": 0.05,
            }
        )

        knowledge = StructuredKnowledge(
            title="Test",
            body="Content",
            uri="https://docs.python.org/test",
            metadata={},
        )

        scores = await gate.evaluate(knowledge)
        assert "total" in scores


class TestCompatibilityInterface:
    """测试兼容性接口"""

    @pytest.mark.asyncio
    async def test_create_enhanced_rules(self):
        """测试创建兼容旧接口的规则"""
        rules = create_enhanced_rules()

        assert len(rules) > 0

        for rule in rules:
            assert hasattr(rule, "name")
            assert hasattr(rule, "evaluate")

            # 测试可调用
            knowledge = StructuredKnowledge(
                title="Test", body="Content", uri="test://placeholder", metadata={}
            )

            score = await rule.evaluate(knowledge)
            assert isinstance(score, float)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
