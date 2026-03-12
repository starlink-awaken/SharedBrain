"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Uri Parser ≡ Test
# 内涵 ≝ {Test, Uri, Parser}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUriParser)}
# 功能 ⊢ {Test_Uri, Uri_Parser, Parser_Init}
# =============================================================================

"""
URIParser 单元测试

测试覆盖:
- URI 解析功能
- URI 验证功能
- URI 规范化功能
- URI 构建功能
- 异常处理
"""

import sys

import pytest

# 添加项目根目录到路径
sys.path.insert(0, "/Volumes/Model/Workspace/SharedBrain")

from nucleus.Z_Microkernel.organs.uri import (
    DomainTier,
    ParsedURI,
    URIFormatError,
    URing,
    URIParser,
    URISchemaViolation,
    ValidationResult,
)


class TestURIParserParse:
    """测试 URI 解析功能"""

    def setup_method(self):
        """每个测试前的设置"""
        self.parser = URIParser()

    def test_parse_valid_uri(self):
        """测试解析有效的 URI"""
        uri = "bos://R3/l2/D-Immunity:audit"
        parsed = self.parser.parse(uri)

        assert parsed.ring == URing.R3
        assert parsed.domain == DomainTier.L2
        assert parsed.organ == "d-immunity"
        assert parsed.interface == "audit"
        assert parsed.bos_uri == "bos://R3/l2/d-immunity:audit"

    def test_parse_uri_all_ring_levels(self):
        """测试解析所有环层级的 URI"""
        test_cases = [
            ("bos://R0/sys/engine:init", URing.R0),
            ("bos://R1/l0/genome:express", URing.R1),
            ("bos://R2/l1/intent:resolve", URing.R2),
            ("bos://R3/l2/law:enforce", URing.R3),
            ("bos://R4/l3/protocol:route", URing.R4),
            ("bos://R5/l4/skill:execute", URing.R5),
        ]

        for uri, expected_ring in test_cases:
            parsed = self.parser.parse(uri)
            assert parsed.ring == expected_ring, f"Failed for URI: {uri}"

    def test_parse_uri_all_domain_tiers(self):
        """测试解析所有域层级的 URI"""
        test_cases = [
            ("bos://R3/sys/engine:boot", DomainTier.SYS),
            ("bos://R3/l0/genome:read", DomainTier.L0),
            ("bos://R3/l1/intent:parse", DomainTier.L1),
            ("bos://R3/l2/law:audit", DomainTier.L2),
            ("bos://R3/l3/protocol:call", DomainTier.L3),
            ("bos://R3/l4/domain:execute", DomainTier.L4),
        ]

        for uri, expected_domain in test_cases:
            parsed = self.parser.parse(uri)
            assert parsed.domain == expected_domain, f"Failed for URI: {uri}"

    def test_parse_uri_without_interface(self):
        """测试解析不带接口名的 URI"""
        uri = "bos://R3/l2/testorgan"
        parsed = self.parser.parse(uri)

        assert parsed.interface == "__default__"

    def test_parse_uri_case_insensitive(self):
        """测试 URI 解析大小写不敏感"""
        uri = "bos://R3/L2/Organ:Interface"
        parsed = self.parser.parse(uri)

        assert parsed.ring == URing.R3
        assert parsed.domain == DomainTier.L2
        assert parsed.organ == "organ"
        assert parsed.interface == "interface"

    def test_parse_invalid_uri_format(self):
        """测试解析无效格式的 URI 抛出异常"""
        invalid_uris = [
            "",
            None,
            "bos://R6/l2/test:test",  # 无效的环层级
            "bos://R3/l5/test:test",  # 无效的域层级
            "sharedbrain://test",  # 错误的前缀
        ]

        for uri in invalid_uris:
            with pytest.raises((URIFormatError, URISchemaViolation)):
                self.parser.parse(uri)

        # 测试大小写不敏感 - 这些应该成功
        parsed1 = self.parser.parse("BOS://R3/L2/TEST:TEST")
        assert parsed1.ring == URing.R3
        parsed2 = self.parser.parse("bos://R3/l2/TEST:TEST")
        assert parsed2.ring == URing.R3

    def test_parse_uri_preserves_raw_uri(self):
        """测试解析保留原始 URI"""
        raw_uri = "bos://R3/L2/Organ:Interface"
        parsed = self.parser.parse(raw_uri)

        assert parsed.raw_uri == raw_uri
        assert parsed.normalized_uri == "bos://r3/l2/organ:interface"


class TestURIParserValidate:
    """测试 URI 验证功能"""

    def setup_method(self):
        self.parser = URIParser()

    def test_validate_valid_uri(self):
        """测试验证有效的 URI"""
        uri = "bos://R3/l2/D-Immunity:audit"
        result = self.parser.validate(uri)

        assert result.is_valid is True
        assert len(result.errors) == 0
        assert len(result.warnings) == 0

    def test_validate_invalid_uri(self):
        """测试验证无效的 URI"""
        invalid_uri = "bos://R6/l2/test:test"  # 无效的环层级
        result = self.parser.validate(invalid_uri)

        assert result.is_valid is False
        assert len(result.errors) > 0

    def test_validate_uri_with_warnings(self):
        """测试验证产生警告的 URI"""
        # 使用保留名称应该产生警告
        uri = "bos://R3/l2/core:service"
        result = self.parser.validate(uri)

        # 应该有警告（保留名称）
        assert len(result.warnings) > 0 or not result.is_valid

    def test_validate_uri_too_long(self):
        """测试验证过长的名称"""
        long_organ = "a" * 65  # 超过 64 字符
        uri = f"bos://R3/l2/{long_organ}:test"
        result = self.parser.validate(uri)

        assert result.is_valid is False
        assert any("过长" in error for error in result.errors)

    def test_validation_result_success(self):
        """测试 ValidationResult.success() 工厂方法"""
        result = ValidationResult.success()

        assert result.is_valid is True
        assert len(result.errors) == 0
        assert len(result.warnings) == 0

    def test_validation_result_failure(self):
        """测试 ValidationResult.failure() 工厂方法"""
        result = ValidationResult.failure(["error1", "error2"], ["warn1"])

        assert result.is_valid is False
        assert len(result.errors) == 2
        assert len(result.warnings) == 1


class TestURIParserNormalize:
    """测试 URI 规范化功能"""

    def setup_method(self):
        self.parser = URIParser()

    def test_normalize_lowercase(self):
        """测试规范化为小写"""
        uri = "BOS://R3/L2/ORGAN:INTERFACE"
        normalized = self.parser.normalize(uri)

        assert normalized == "bos://r3/l2/organ:interface"

    def test_normalize_remove_redundant_slashes(self):
        """测试移除冗余斜杠"""
        uri = "bos://R3//l2///organ:interface"
        normalized = self.parser.normalize(uri)

        assert normalized == "bos://r3/l2/organ:interface"

    def test_normalize_add_default_interface(self):
        """测试添加默认接口名"""
        uri = "bos://R3/l2/organ"
        normalized = self.parser.normalize(uri)

        assert ":__default__" in normalized

    def test_normalize_strip_whitespace(self):
        """测试移除首尾空白"""
        uri = "  bos://R3/l2/organ:interface  "
        normalized = self.parser.normalize(uri)

        assert normalized == "bos://r3/l2/organ:interface"

    def test_normalize_empty_uri(self):
        """测试空 URI 抛出异常"""
        with pytest.raises(URIFormatError):
            self.parser.normalize("")


class TestURIParserBuild:
    """测试 URI 构建功能"""

    def setup_method(self):
        self.parser = URIParser()

    def test_build_valid_uri(self):
        """测试构建有效的 URI"""
        uri = self.parser.build("R3", "l2", "D-Immunity", "audit")

        assert uri == "bos://R3/l2/d-immunity:audit"

    def test_build_uri_invalid_ring(self):
        """测试构建无效环层级的 URI"""
        with pytest.raises(URISchemaViolation):
            self.parser.build("R6", "l2", "organ", "interface")

    def test_build_uri_invalid_domain(self):
        """测试构建无效域层级的 URI"""
        with pytest.raises(URISchemaViolation):
            self.parser.build("R3", "l5", "organ", "interface")

    def test_build_uri_invalid_organ(self):
        """测试构建无效器官名的 URI"""
        with pytest.raises(URISchemaViolation):
            self.parser.build("R3", "l2", "_invalid", "interface")

    def test_build_uri_invalid_interface(self):
        """测试构建无效接口名的 URI"""
        with pytest.raises(URISchemaViolation):
            self.parser.build("R3", "l2", "organ", "_invalid")


class TestParsedURI:
    """测试 ParsedURI 数据类"""

    def test_parsed_uri_immutable(self):
        """测试 ParsedURI 是不可变的"""
        parsed = ParsedURI(
            ring=URing.R3,
            domain=DomainTier.L2,
            organ="test",
            interface="api",
            raw_uri="bos://R3/l2/test:api",
            normalized_uri="bos://r3/l2/test:api",
        )

        # 尝试修改应该抛出异常
        with pytest.raises(Exception):  # noqa: B017  # frozen dataclass raises FrozenInstanceError
            parsed.organ = "modified"

    def test_parsed_uri_bos_uri_property(self):
        """测试 bos_uri 属性"""
        parsed = ParsedURI(
            ring=URing.R3,
            domain=DomainTier.L2,
            organ="test",
            interface="api",
            raw_uri="bos://R3/l2/test:api",
            normalized_uri="bos://r3/l2/test:api",
        )

        assert parsed.bos_uri == "bos://R3/l2/test:api"


class TestPerformance:
    """性能测试"""

    def setup_method(self):
        self.parser = URIParser()

    def test_parse_performance(self):
        """测试解析性能 - 应 < 5ms"""
        import time

        uri = "bos://R3/l2/D-Immunity:audit"
        iterations = 1000

        start = time.perf_counter()
        for _ in range(iterations):
            self.parser.parse(uri)
        end = time.perf_counter()

        avg_time_ms = (end - start) / iterations * 1000
        assert avg_time_ms < 5, f"Average parse time {avg_time_ms}ms exceeds 5ms"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
