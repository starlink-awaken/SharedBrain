#!/usr/bin/env python3
"""
Unit Tests for Quality Probe

测试覆盖:
- Frontmatter 检测 (缺失、格式错误、字段验证)
- 命名规范检查
- 形式化摘要检测
- AI Context 检测
- 综合评分计算
- 边界情况处理

Coverage Target: >85%
"""

import pytest
import tempfile
import yaml
from pathlib import Path
from datetime import datetime

# Import Quality Probe
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from organs.D_Logos.organs.quality_probe import (
    QualityProbe, 
    QualityIssue, 
    ScanResult, 
    Severity
)


class TestFrontmatterDetection:
    """测试 Frontmatter 检测"""
    
    def test_valid_frontmatter(self):
        """测试有效的 frontmatter"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

# Document Title

Content here.
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 应该没有 frontmatter 相关问题
            fm_issues = [i for i in result.issues if i.check_type == 'frontmatter']
            assert len(fm_issues) == 0, f"Unexpected frontmatter issues: {fm_issues}"
            assert result.score >= 85, f"Score too low: {result.score}"
    
    def test_missing_frontmatter(self):
        """测试缺失 frontmatter"""
        content = """# Document Title

Content without frontmatter.
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 应该有缺失 frontmatter 的问题
            fm_issues = [i for i in result.issues if i.check_type == 'frontmatter']
            assert len(fm_issues) > 0, "Expected missing frontmatter issue"
            assert any('Missing' in i.message or 'missing' in i.message.lower() 
                      for i in fm_issues), "Should report missing frontmatter"
    
    def test_invalid_yaml_syntax(self):
        """测试无效 YAML 语法"""
        content = """---
Type: Architecture
Status: ACTIVE
Owner: @Unassigned  # @ without quotes is invalid YAML
---

# Title
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 应该有 YAML 语法错误
            fm_issues = [i for i in result.issues if i.check_type == 'frontmatter']
            assert len(fm_issues) > 0, "Should detect invalid YAML"
    
    def test_multiple_frontmatter_blocks(self):
        """测试多个 frontmatter 块"""
        content = """---
Owner: '@Unassigned'
---

---
Type: Architecture
Status: ACTIVE
---

# Title
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 第一个 frontmatter 会被解析，但缺少必需字段
            fm_issues = [i for i in result.issues if i.check_type == 'frontmatter']
            assert len(fm_issues) > 0, "Should detect incomplete frontmatter"
    
    def test_alternative_field_names(self):
        """测试替代字段名"""
        # Version 可用 Updated 替代
        content = """---
Type: Architecture
Status: ACTIVE
Updated: 2026-03-13
Author: '@Prime'  # Author 可替代 Owner
Authority: docs/AGENTS.md
---

# Title
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 不应该有 Version 和 Owner 缺失的问题
            fm_issues = [i for i in result.issues if i.check_type == 'frontmatter']
            version_missing = any('Version' in i.message for i in fm_issues)
            owner_missing = any('Owner' in i.message for i in fm_issues)
            
            assert not version_missing, "Should accept Updated as alternative to Version"
            assert not owner_missing, "Should accept Author as alternative to Owner"


class TestNamingConvention:
    """测试命名规范检查"""
    
    def test_valid_naming(self):
        """测试有效的文件命名"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

# Title
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # 使用符合规范的名称
            file_path = Path(tmpdir) / "20-valid-document-name.md"
            file_path.write_text(content)
            
            probe = QualityProbe()
            result = probe.scan(file_path)
            
            naming_issues = [i for i in result.issues if i.check_type == 'naming']
            assert len(naming_issues) == 0, f"Unexpected naming issues: {naming_issues}"
    
    def test_lowercase_filename(self):
        """测试小写文件名"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

# Title
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # 全小写可能违反某些命名规范
            file_path = Path(tmpdir) / "my-document.md"
            file_path.write_text(content)
            
            probe = QualityProbe()
            result = probe.scan(file_path)
            
            # 具体取决于命名规则配置
            # 这个测试验证工具不会崩溃


class TestFormalSummary:
    """测试形式化摘要检测"""
    
    def test_valid_formal_summary(self):
        """测试有效的形式化摘要"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : Clear goal statement
    Define(Scope)   : Clear scope definition
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

# Title
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            summary_issues = [i for i in result.issues if i.check_type == 'formal_summary']
            assert len(summary_issues) == 0, f"Unexpected formal_summary issues: {summary_issues}"
    
    def test_missing_formal_summary(self):
        """测试缺失形式化摘要"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

# Title

No formal summary section.
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            summary_issues = [i for i in result.issues if i.check_type == 'formal_summary']
            assert len(summary_issues) > 0, "Should detect missing formal summary"


class TestAIContext:
    """测试 AI Context 检测"""
    
    def test_valid_ai_context(self):
        """测试有效的 AI Context"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

## 🤖 AI Semantic Context

> **AI 指引**: Clear guidance for AI usage

# Title
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            ai_issues = [i for i in result.issues if i.check_type == 'ai_context']
            assert len(ai_issues) == 0, f"Unexpected ai_context issues: {ai_issues}"
    
    def test_missing_ai_context(self):
        """测试缺失 AI Context"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

# Title

No AI context section.
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            ai_issues = [i for i in result.issues if i.check_type == 'ai_context']
            assert len(ai_issues) > 0, "Should detect missing AI context"


class TestScoreCalculation:
    """测试评分计算"""
    
    def test_perfect_score(self):
        """测试满分情况"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : Goal
    Define(Scope)   : Scope
□ (Success_Criteria)
Constraint: "[!!]"
```

## 🤖 AI Semantic Context

> **AI 指引**: Guidance

# Valid-Document-Name
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = Path(tmpdir) / "99-valid-document-name.md"
            file_path.write_text(content)
            
            probe = QualityProbe()
            result = probe.scan(file_path)
            
            assert result.score == 100.0, f"Expected perfect score, got {result.score}"
            assert len(result.issues) == 0, f"Expected no issues, got {len(result.issues)}"
    
    def test_zero_score(self):
        """测试零分情况 (理论上)"""
        content = """# No Frontmatter
No formal summary
No AI context
bad naming
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 不一定零分，但应该很低 (60 分左右)
            assert result.score < 70, f"Score should be very low, got {result.score}"
    
    def test_critical_issues_weight(self):
        """测试 Critical 问题的权重"""
        # 创建有 Critical 问题的文档
        content = """---
Type: Architecture
Status: ACTIVE
---

# Title
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            critical_issues = [i for i in result.issues if i.severity == Severity.CRITICAL]
            major_issues = [i for i in result.issues if i.severity == Severity.MAJOR]
            
            # Critical 问题应该显著影响分数
            assert len(critical_issues) > 0 or len(major_issues) > 0


class TestScanResult:
    """测试扫描结果数据结构"""
    
    def test_scan_result_to_dict(self):
        """测试 ScanResult 序列化"""
        from pathlib import Path
        
        issue = QualityIssue(
            file_path=Path("test.md"),
            check_type="frontmatter",
            severity=Severity.MAJOR,
            message="Test issue",
            suggestion="Fix it"
        )
        
        result = ScanResult(
            file_path=Path("test.md"),
            issues=[issue],
            score=75.0,
            scan_duration_ms=10.5
        )
        
        result_dict = result.to_dict()
        
        assert 'file_path' in result_dict
        assert 'issues' in result_dict
        assert 'score' in result_dict
        assert result_dict['score'] == 75.0
        assert result_dict['issues_count'] == 1
    
    def test_quality_issue_to_dict(self):
        """测试 QualityIssue 序列化"""
        issue = QualityIssue(
            file_path=Path("test.md"),
            check_type="test_check",
            severity=Severity.MINOR,
            message="Test message",
            suggestion="Test suggestion",
            line_number=42,
            auto_fixable=True,
            context={'key': 'value'}
        )
        
        issue_dict = issue.to_dict()
        
        assert issue_dict['file_path'] == "test.md"
        assert issue_dict['check_type'] == "test_check"
        assert issue_dict['severity'] == "minor"
        assert issue_dict['auto_fixable'] is True
        assert issue_dict['context'] == {'key': 'value'}


class TestEdgeCases:
    """测试边界情况"""
    
    def test_empty_file(self):
        """测试空文件"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write("")
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 不应该崩溃，应该有多个问题
            assert len(result.issues) > 0
    
    def test_only_frontmatter(self):
        """测试只有 frontmatter 的文件"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 应该有形式化摘要和 AI Context 缺失的问题
            assert len(result.issues) >= 2
    
    def test_unicode_content(self):
        """测试 Unicode 内容"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

中文内容和 emoji 🎉

# 标题
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 不应该因为 Unicode 崩溃
            assert result.score >= 0
    
    def test_very_long_file(self):
        """测试超长文件"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

# Title

""" + "Lorem ipsum. " * 10000
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 不应该因为文件太长崩溃
            assert isinstance(result, ScanResult)


class TestDirectoryScan:
    """测试目录扫描"""
    
    def test_scan_directory(self):
        """测试扫描整个目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            
            # 创建几个测试文件
            for i in range(3):
                file_path = tmpdir_path / f"test_{i}.md"
                file_path.write_text(f"""---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Tester'
Authority: test.md
---

## 0. 形式化摘要 ≝

```logic
Test : Test
```

## 🤖 AI Semantic Context

> **AI**: Test

# Test {i}
""")
            
            probe = QualityProbe()
            results = probe.scan_directory(tmpdir_path)
            
            assert len(results) == 3
            assert all(isinstance(r, ScanResult) for r in results)
    
    def test_scan_with_exclude_pattern(self):
        """测试带排除模式的扫描"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            
            # 创建正常文件和归档文件
            (tmpdir_path / "active.md").write_text("""---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Tester'
Authority: test.md
---
""")
            
            (tmpdir_path / "archive.md").write_text("""---
Type: Test
Status: ARCHIVED
---
""")
            
            probe = QualityProbe()
            results = probe.scan_directory(
                tmpdir_path,
                exclude_patterns=['.*archive.*']  # Use regex pattern instead of glob
            )
            
            # 应该只扫描 active.md
            assert len(results) == 1
            assert 'active.md' in str(results[0].file_path)


class TestAutoGeneratedMetadata:
    """测试自动生成元数据检测"""
    
    def test_detect_auto_generated_metadata(self):
        """测试检测自动生成的元数据"""
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for test.md'
Tags:
  - auto-metadata
---

# Title
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 应该检测到自动生成元数据
            auto_meta_issues = [i for i in result.issues if 'auto' in i.message.lower() or 'AUTO' in i.message]
            assert len(auto_meta_issues) > 0, "Should detect auto-generated metadata"
    
    def test_invalid_status_value(self):
        """测试无效的状态值"""
        content = """---
Type: Architecture
Status: Active  # Should be ACTIVE (uppercase)
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

# Title
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(content)
            f.flush()
            
            probe = QualityProbe()
            result = probe.scan(Path(f.name))
            
            # 应该检测到状态值不规范
            status_issues = [i for i in result.issues if 'status' in i.message.lower() or 'Status' in i.message]
            assert len(status_issues) > 0, "Should detect non-standard status value"


class TestVerboseOutput:
    """测试详细输出模式"""
    
    def test_scan_with_logging(self):
        """测试带日志的扫描"""
        import logging
        
        content = """---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Test : Test
```

## 🤖 AI Semantic Context

> **AI**: Test

# Valid-Name
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            file_path = Path(tmpdir) / "99-valid-name.md"
            file_path.write_text(content)
            
            # 启用日志
            logging.basicConfig(level=logging.INFO)
            probe = QualityProbe()
            result = probe.scan(file_path)
            
            # 应该接近满分 (可能因为某些细微规则不是完全 100)
            assert result.score >= 95, f"Expected high score, got {result.score}"


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
