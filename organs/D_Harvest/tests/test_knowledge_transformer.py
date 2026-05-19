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
# Test Knowledge Transformer ≡ Test
# 内涵 ≝ {Test, Knowledge, Transformer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestKnowledgeTransformer)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Transformer, Transformer_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
"""
KnowledgeTransformer 集成测试

验证统一转换器生成的三元组 Schema 一致性。
"""
from typing import Any

import pytest

from organs.D_Harvest.shared.knowledge_transformer import (
    KnowledgeToTripleTransformer,
    transform_knowledge_item,
)


class TestKnowledgeToTripleTransformer:
    """测试统一转换器"""

    @pytest.fixture
    def sample_item(self) -> dict[str, Any]:
        """示例知识条目"""
        return {
            "id": 1,
            "uri": "https://example.com/article",
            "title": "测试标题",
            "body": "测试正文内容，足够长以测试截断逻辑" * 50,
            "quality_score": 0.8,
            "harvested_at": "2024-01-01T00:00:00Z",
            "visibility": "private",
            "metadata": {"author": "张三", "tag": "test"},
        }

    def test_basic_triples_generation(self, sample_item: dict[str, Any]) -> None:
        """测试基本三元组生成"""
        transformer = KnowledgeToTripleTransformer()
        result = transformer.transform(sample_item)

        assert result.success
        assert len(result.triples) > 0

        # 验证必需的三元组存在
        predicates = [t.predicate for t in result.triples]
        assert "rdf_type" in predicates
        assert "dct_title" in predicates
        assert "dct_source" in predicates
        assert "dct_description" in predicates
        assert "bos_qualityScore" in predicates
        assert "bos_harvestedAt" in predicates
        assert "bos_visibility" in predicates

    def test_quality_threshold(self, sample_item: dict[str, Any]) -> None:
        """测试质量门槛验证"""
        transformer = KnowledgeToTripleTransformer(quality_threshold=0.6)

        # 质量通过
        sample_item["quality_score"] = 0.8
        result = transformer.transform(sample_item, validate_quality=True)
        assert result.success

        # 质量不通过
        sample_item["quality_score"] = 0.3
        result = transformer.transform(sample_item, validate_quality=True)
        assert not result.success
        assert "below threshold" in result.error

    def test_source_domain_extraction(self, sample_item: dict[str, Any]) -> None:
        """测试来源域提取"""
        transformer = KnowledgeToTripleTransformer()
        result = transformer.transform(sample_item)

        # 验证来源域三元组
        source_triples = [t for t in result.triples if t.predicate == "rdf_type" and t.object == "KnowledgeSource"]
        assert len(source_triples) == 1
        assert "source_example.com" in source_triples[0].subject

        # 验证关联三元组
        ref_triples = [t for t in result.triples if t.predicate == "dct_sourceRef"]
        assert len(ref_triples) == 1

    def test_metadata_extension(self, sample_item: dict[str, Any]) -> None:
        """测试元数据扩展"""
        transformer = KnowledgeToTripleTransformer()
        result = transformer.transform(sample_item)

        # 验证元数据三元组
        meta_triples = [t for t in result.triples if t.predicate.startswith("bos_meta_")]
        assert len(meta_triples) == 2  # author, tag

    def test_truncation(self, sample_item: dict[str, Any]) -> None:
        """测试内容截断"""
        # 标题截断到 500
        sample_item["title"] = "A" * 1000
        transformer = KnowledgeToTripleTransformer()
        result = transformer.transform(sample_item)

        title_triple = [t for t in result.triples if t.predicate == "dct_title"][0]
        assert len(title_triple.object) == 500

        # 正文截断到 2000
        sample_item["body"] = "B" * 5000
        result = transformer.transform(sample_item)

        body_triple = [t for t in result.triples if t.predicate == "dct_description"][0]
        assert len(body_triple.object) == 2000
        assert body_triple.metadata.get("truncated") is True

    def test_convenience_function(self, sample_item: dict[str, Any]) -> None:
        """测试便捷函数"""
        triples = transform_knowledge_item(sample_item, quality_threshold=0.6)
        assert len(triples) > 0

        # 质量不通过应抛出异常
        sample_item["quality_score"] = 0.3
        with pytest.raises(ValueError) as exc_info:
            transform_knowledge_item(sample_item, quality_threshold=0.6)
        assert "below threshold" in str(exc_info.value)


class TestTripleSchemaConsistency:
    """测试三元组 Schema 一致性"""

    def test_schema_matches_importer(self) -> None:
        """验证 Schema 与 Organs Importer 对齐"""
        # 参考 Importer 的 Schema:
        # - (knowledge_{id}, "rdf_type", "KnowledgeItem")
        # - (knowledge_{id}, "dct_title", title[:500])
        # - (knowledge_{id}, "dct_source", uri[:1000])
        # - (knowledge_{id}, "dct_description", body[:2000])
        # - (knowledge_{id}, "bos_qualityScore", score)
        # - (knowledge_{id}, "bos_harvestedAt", timestamp)
        # - (knowledge_{id}, "bos_visibility", visibility)

        item = {
            "id": 42,
            "uri": "https://test.com/page",
            "title": "Test",
            "body": "Content",
            "quality_score": 0.7,
            "harvested_at": "2024-06-01T12:00:00Z",
            "visibility": "federated",
            "metadata": {},
        }

        transformer = KnowledgeToTripleTransformer()
        result = transformer.transform(item)

        # 验证关键谓词
        predicates = {t.predicate for t in result.triples}
        expected_predicates = {
            "rdf_type",
            "dct_title",
            "dct_source",
            "dct_description",
            "bos_qualityScore",
            "bos_harvestedAt",
            "bos_visibility",
        }
        assert expected_predicates.issubset(predicates)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
