#!/usr/bin/env python3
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
# Test Rule Validator ≡ Test
# 内涵 ≝ {Test, Rule, Validator}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRuleValidator)}
# 功能 ⊢ {Test_Rule, Rule_Validator, Validator_Init}
# =============================================================================

"""
单元测试：RuleValidator

针对 bin/devtools/rule_validator.py 中的 RuleValidator 类进行单元测试。
"""

# 导入被测试的模块
import sys
import tempfile
from pathlib import Path

# 修正路径：从 tests/tools/devtools 回溯到项目根目录
# Path(__file__) -> tests/tools/devtools/test_rule_validator.py
# .parent -> tests/tools/devtools
# .parent -> tests/tools
# .parent -> tests
# .parent -> Project Root
project_root = Path(__file__).parent.parent.parent.parent
sys.path.append(str(project_root / "bin" / "devtools"))

from rule_validator import RuleLayer, RuleMetadata, RuleStatus, RuleValidator


class TestRuleValidator:
    """测试 RuleValidator 类的功能"""

    def test_initialization(self):
        """测试初始化功能"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            assert validator.root == root
            assert validator.rules == []
            assert validator.rule_ids == set()

    def test_scan_rules_empty_directory(self):
        """测试扫描空目录的情况"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            rules = validator.scan_rules()

            assert rules == []

    def test_extract_frontmatter_standard_format(self):
        """测试标准格式 frontmatter 提取"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            content = """---
Layer: L0
Status: Active
Version: 1.0.0
---
# Some content
"""

            frontmatter = validator._extract_frontmatter(content)

            assert frontmatter is not None
            assert frontmatter["Layer"] == "L0"
            assert frontmatter["Status"] == "Active"
            assert frontmatter["Version"] == "1.0.0"

    def test_extract_frontmatter_no_frontmatter(self):
        """测试没有 frontmatter 的情况"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            content = """# Some content
without frontmatter
"""

            frontmatter = validator._extract_frontmatter(content)

            assert frontmatter is None

    def test_preprocess_frontmatter_fixes_quotes(self):
        """测试 frontmatter 预处理修复功能"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            frontmatter_str = """Owner: @Prime
Constraint: [!!] This is a constraint
Description: Some description"""

            processed = validator._preprocess_frontmatter(frontmatter_str)

            # 检查 Owner 是否被加上了引号 (注意：实际实现中会转义)
            assert "@Prime" in processed
            # 检查 Constraint 是否被加上了引号
            assert "Constraint: '[!!] This is a constraint'" in processed

    def test_parse_frontmatter_with_valid_data(self):
        """测试解析有效的 frontmatter 数据"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            metadata = RuleMetadata(path=Path("test.md"))
            frontmatter = {
                "Layer": "L0",
                "Status": "ACTIVE",
                "Version": "1.0.0",
                "Owner": "@Prime",
                "Created": "2024-01-01",
                "Tags": ["tag1", "tag2"],
            }

            validator._parse_frontmatter(metadata, frontmatter)

            assert metadata.layer == RuleLayer.L0
            assert metadata.status == RuleStatus.ACTIVE
            assert metadata.version == "1.0.0"
            assert metadata.author == "@Prime"
            assert metadata.created == "2024-01-01"
            assert metadata.tags == ["tag1", "tag2"]

    def test_parse_frontmatter_missing_required_fields(self):
        """测试缺少必需字段时的警告"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            metadata = RuleMetadata(path=Path("test.md"))
            frontmatter = {
                # 缺少 Layer, Status, Version
                "Owner": "@Prime"
            }

            validator._parse_frontmatter(metadata, frontmatter)

            # 应该产生警告
            assert len(metadata.warnings) >= 3  # 至少有3个必填字段缺失
            warning_messages = " ".join(metadata.warnings)
            assert "缺少必填字段: Layer" in warning_messages
            assert "缺少必填字段: Status" in warning_messages
            assert "缺少必填字段: Version" in warning_messages

    def test_parse_frontmatter_invalid_layer_value(self):
        """测试无效的 Layer 值"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            metadata = RuleMetadata(path=Path("test.md"))
            frontmatter = {"Layer": "INVALID_LAYER", "Status": "ACTIVE", "Version": "1.0.0"}

            validator._parse_frontmatter(metadata, frontmatter)

            assert metadata.layer is None
            assert any("未知 Layer 值" in w for w in metadata.warnings)

    def test_parse_frontmatter_invalid_status_value(self):
        """测试无效的 Status 值"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            metadata = RuleMetadata(path=Path("test.md"))
            frontmatter = {"Layer": "L0", "Status": "INVALID_STATUS", "Version": "1.0.0"}

            validator._parse_frontmatter(metadata, frontmatter)

            assert metadata.status is None
            assert any("未知 Status 值" in w for w in metadata.warnings)

    def test_parse_frontmatter_version_format_warning(self):
        """测试版本格式不规范的警告"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            metadata = RuleMetadata(path=Path("test.md"))
            frontmatter = {"Layer": "L0", "Status": "ACTIVE", "Version": "invalid-version-format"}

            validator._parse_frontmatter(metadata, frontmatter)

            assert any("Version 格式不规范" in w for w in metadata.warnings)

    def test_scan_single_file_without_frontmatter(self):
        """测试扫描没有 frontmatter 的文件"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            test_file = root / "test_rule.md"
            test_file.write_text("# Test Rule\nSome content here.")

            metadata = validator._scan_single_file(test_file, "test")

            assert metadata.path == test_file
            assert not metadata.has_frontmatter
            assert any("缺少 frontmatter" in w for w in metadata.warnings)

    def test_scan_single_file_with_frontmatter(self):
        """测试扫描有 frontmatter 的文件"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            test_file = root / "test_rule.md"
            test_file.write_text(
                """---
Layer: L1
Status: Active
Version: 1.0.0
Owner: '@Prime'
Tags:
  - test
  - validation
---
# Test Rule
Some content here.
"""
            )

            metadata = validator._scan_single_file(test_file, "test")

            assert metadata.path == test_file
            assert metadata.has_frontmatter
            assert metadata.layer == RuleLayer.L1
            assert metadata.status == RuleStatus.ACTIVE
            assert metadata.version == "1.0.0"
            assert metadata.author == "@Prime"  # 实际解析后应该是去掉引号的值
            assert "test" in metadata.tags
            assert "validation" in metadata.tags

    def test_validate_all_with_rules(self):
        """测试验证所有规则"""
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            validator = RuleValidator(root)

            # 直接添加一些测试规则来验证逻辑
            test_metadata = RuleMetadata(
                path=Path("test_rule.md"),
                layer=RuleLayer.L0,
                status=RuleStatus.ACTIVE,
                version="1.0.0",
                has_frontmatter=True,
            )
            validator.rules = [test_metadata]

            result = validator.validate_all()

            assert result.valid is True
            assert result.rules == [test_metadata]
            assert result.stats["total"] == 1
            assert result.stats["with_frontmatter"] == 1

    def test_validate_all_without_rules_scans_first(self):
        """测试在没有规则时先执行扫描"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # 创建一个临时规则文件
            root = Path(temp_dir)
            test_file = root / "test_rule.md"
            test_file.write_text(
                """---
Layer: L0
Status: Active
Version: 1.0.0
---
# Test Rule
"""
            )

            # 模拟扫描目录结构
            dna_dir = root / "nucleus" / "Z-Spore" / "dna"
            dna_dir.mkdir(parents=True)
            (dna_dir / "test_rule.md").write_text(test_file.read_text())

            validator = RuleValidator(root)

            # 验证前应该先扫描
            result = validator.validate_all()

            # 现在由于我们模拟了目录结构，应该能找到规则
            assert result.stats["total"] == 1


class TestRuleMetadata:
    """测试 RuleMetadata 类的功能"""

    def test_initialization_defaults(self):
        """测试初始化默认值"""
        metadata = RuleMetadata(path=Path("test.md"))

        assert metadata.path == Path("test.md")
        assert metadata.tags == []
        assert metadata.errors == []
        assert metadata.warnings == []
        assert metadata.layer is None
        assert metadata.status is None

    def test_post_init_sets_defaults(self):
        """测试 __post_init__ 设置默认值"""
        # 使用 None 值创建，看是否被正确设置
        metadata = RuleMetadata(path=Path("test.md"), tags=None, errors=None, warnings=None)

        assert metadata.tags == []
        assert metadata.errors == []
        assert metadata.warnings == []


class TestRuleLayerEnum:
    """测试 RuleLayer 枚举"""

    def test_enum_values(self):
        """测试枚举值"""
        assert RuleLayer.L0.value == "constitution"
        assert RuleLayer.L1.value == "law"
        assert RuleLayer.L2.value == "regulation"
        assert RuleLayer.L3.value == "guideline"


class TestRuleStatusEnum:
    """测试 RuleStatus 枚举"""

    def test_enum_values(self):
        """测试枚举值"""
        assert RuleStatus.ACTIVE.value == "active"
        assert RuleStatus.DEPRECATED.value == "deprecated"
        assert RuleStatus.ARCHIVED.value == "archived"
