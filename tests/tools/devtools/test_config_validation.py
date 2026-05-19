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
# Test Config Validation ≡ Test
# 内涵 ≝ {Test, Config, Validation}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConfigValidation)}
# 功能 ⊢ {Test_Config, Config_Validation, Validation_Init}
# =============================================================================

"""
配置验证单元测试

基于 architecture-evolution-master-plan-v2.0
Week 3 交付物: 配置验证层测试
"""

from pathlib import Path

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.tools.devtools.bootstrap import ensure_project_root_on_sys_path

BOS_ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[3])

import pytest

from bin.devtools.rules.rule_models import (
    RuleLayer,
    RuleMetadata,
    RuleStatus,
)


class TestRuleMetadata:
    """测试 RuleMetadata 模型"""

    def test_valid_metadata(self):
        """测试有效元数据验证通过"""
        metadata = RuleMetadata(
            Type="Standard",
            Status="ACTIVE",
            Layer="L0",
            Version="1.0.0",
            Owner="@Prime",
        )
        assert metadata.Type == "Standard"
        assert metadata.Status == "ACTIVE"
        assert metadata.Layer == "L0"
        assert metadata.Version == "1.0.0"

    def test_version_normalization(self):
        """测试版本号归一化"""
        # 数字版本应该转换为字符串
        metadata = RuleMetadata(
            Type="Standard",
            Status="ACTIVE",
            Layer="L0",
            Version=1.0,
        )
        assert metadata.Version == "1.0"

    def test_get_layer_enum(self):
        """测试获取 Layer 枚举"""
        metadata = RuleMetadata(
            Type="Standard",
            Status="ACTIVE",
            Layer="L0",
            Version="1.0.0",
        )
        layer_enum = metadata.get_layer_enum()
        assert layer_enum == RuleLayer.L0
        assert layer_enum.value == "constitution"

    def test_get_status_enum(self):
        """测试获取 Status 枚举"""
        metadata = RuleMetadata(
            Type="Standard",
            Status="ACTIVE",
            Layer="L0",
            Version="1.0.0",
        )
        status_enum = metadata.get_status_enum()
        assert status_enum == RuleStatus.ACTIVE
        assert status_enum.value == "active"

    def test_has_required_fields_all_present(self):
        """测试所有必填字段都存在"""
        metadata = RuleMetadata(
            Type="Standard",
            Status="ACTIVE",
            Layer="L0",
            Version="1.0.0",
        )
        has_required, missing = metadata.has_required_fields()
        assert has_required is True
        assert missing == []

    def test_has_required_fields_missing_some(self):
        """测试缺少部分必填字段"""
        metadata = RuleMetadata(
            Type="Standard",
            # Status 缺失
            # Layer 缺失
            Version="1.0.0",
        )
        has_required, missing = metadata.has_required_fields()
        assert has_required is False
        assert "Layer" in missing
        assert "Status" in missing

    def test_extra_fields_allowed(self):
        """测试允许额外字段"""
        metadata = RuleMetadata(
            Type="Standard",
            Status="ACTIVE",
            Layer="L0",
            Version="1.0.0",
            Summary="测试摘要",
            Description="测试描述",
            Tags=["tag1", "tag2"],
        )
        # 额外字段应该存储在 __dict__ 中
        assert metadata.Summary == "测试摘要"
        assert metadata.Description == "测试描述"
        assert metadata.Tags == ["tag1", "tag2"]


class TestLayerEnum:
    """测试 RuleLayer 枚举"""

    def test_from_string_l0(self):
        """测试从字符串解析 L0"""
        assert RuleLayer.from_string("L0") == RuleLayer.L0
        assert RuleLayer.from_string("constitution") == RuleLayer.L0
        assert RuleLayer.from_string("L0-Constitution") == RuleLayer.L0

    def test_from_string_l1(self):
        """测试从字符串解析 L1"""
        assert RuleLayer.from_string("L1") == RuleLayer.L1
        assert RuleLayer.from_string("law") == RuleLayer.L1

    def test_from_string_l2(self):
        """测试从字符串解析 L2"""
        assert RuleLayer.from_string("L2") == RuleLayer.L2
        assert RuleLayer.from_string("regulation") == RuleLayer.L2

    def test_from_string_l3(self):
        """测试从字符串解析 L3"""
        assert RuleLayer.from_string("L3") == RuleLayer.L3
        assert RuleLayer.from_string("guideline") == RuleLayer.L3

    def test_from_string_invalid(self):
        """测试无效字符串返回 None"""
        assert RuleLayer.from_string("invalid") is None
        assert RuleLayer.from_string("") is None
        assert RuleLayer.from_string(None) is None


class TestStatusEnum:
    """测试 RuleStatus 枚举"""

    def test_from_string_active(self):
        """测试从字符串解析 ACTIVE"""
        assert RuleStatus.from_string("ACTIVE") == RuleStatus.ACTIVE
        assert RuleStatus.from_string("active") == RuleStatus.ACTIVE
        assert RuleStatus.from_string("Active") == RuleStatus.ACTIVE

    def test_from_string_deprecated(self):
        """测试从字符串解析 DEPRECATED"""
        assert RuleStatus.from_string("DEPRECATED") == RuleStatus.DEPRECATED
        assert RuleStatus.from_string("deprecated") == RuleStatus.DEPRECATED

    def test_from_string_archived(self):
        """测试从字符串解析 ARCHIVED"""
        assert RuleStatus.from_string("ARCHIVED") == RuleStatus.ARCHIVED
        assert RuleStatus.from_string("archived") == RuleStatus.ARCHIVED

    def test_from_string_invalid(self):
        """测试无效字符串返回 None"""
        assert RuleStatus.from_string("invalid") is None
        assert RuleStatus.from_string("") is None
        assert RuleStatus.from_string(None) is None


class TestRealWorldRules:
    """测试真实规则文件"""

    def test_load_real_rule_files(self):
        """测试加载真实规则文件（如果可用）"""
        dna_dir = BOS_ROOT / "nucleus" / "Z-Spore" / "dna"
        if not dna_dir.exists():
            pytest.skip("Z-Spore/dna directory not found")

        md_files = list(dna_dir.glob("*.md"))
        assert len(md_files) > 0, "No .md files found in Z-Spore/dna"

        # 至少验证一个文件有 frontmatter
        # (这里不做完整的 frontmatter 解析，只验证文件存在)
        assert len(md_files) >= 5, "Expected at least 5 rule files"
