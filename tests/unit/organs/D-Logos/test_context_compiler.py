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
# Test Context Compiler ≡ Test
# 内涵 ≝ {Test, Context, Compiler}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestContextCompiler)}
# 功能 ⊢ {Test_Context, Context_Compiler, Compiler_Init}
# =============================================================================

"""Tests for the context_compiler module.

Validates parsing, schema enforcement, and missing-context detection
for AGENTS.md files.
"""

from pathlib import Path

from organs.D_Logos.organs.context_compiler import (
    ValidationResult,
    find_missing_contexts,
    parse_agents_file,
    validate_agents_file,
)

# ---------------------------------------------------------------------------
# Fixture: a complete, valid AGENTS.md body
# ---------------------------------------------------------------------------

VALID_AGENTS_MD = """\
---
Type: ModuleNavigator
Layer: L2
Domain: test
Status: ACTIVE
Updated: 2026-03-07
Authority: 3
Compiled-From: []
---

# 🧪 Test Module — Test description

## 🗺️ 位置与职责

> Test directory for unit testing.

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `sub/` | 子目录 | 测试时 |

## ✍️ 操作规范

### 命名规范
- Python 模块: snake_case.py

### 约束
- 无

## 🔗 依赖关系

- **依赖于**: None
- **被依赖于**: None
- **对外接口**: None

## ✅ 验证与测试

```bash
python3 -m pytest tests/unit/test/ -q
```

## 📚 文档位置

| 类型 | 路径 |
|------|------|
| 文档 | docs/ |

## 🔄 如何更新本文件

手动维护。
"""

# ===========================================================================
# validate_agents_file
# ===========================================================================


class TestValidateAgentsFile:
    def test_valid_file_passes(self, tmp_path: Path) -> None:
        agents = tmp_path / "AGENTS.md"
        agents.write_text(VALID_AGENTS_MD, encoding="utf-8")
        result = validate_agents_file(agents)
        assert result.is_valid, f"Expected valid, got errors: {[i.message for i in result.issues]}"

    def test_missing_file_returns_error(self, tmp_path: Path) -> None:
        result = validate_agents_file(tmp_path / "AGENTS.md")
        assert not result.is_valid
        assert result.error_count >= 1

    def test_missing_frontmatter_key(self, tmp_path: Path) -> None:
        content = VALID_AGENTS_MD.replace("Type: ModuleNavigator\n", "")
        agents = tmp_path / "AGENTS.md"
        agents.write_text(content, encoding="utf-8")
        result = validate_agents_file(agents)
        assert result.error_count >= 1

    def test_invalid_layer_returns_error(self, tmp_path: Path) -> None:
        content = VALID_AGENTS_MD.replace("Layer: L2", "Layer: L99")
        agents = tmp_path / "AGENTS.md"
        agents.write_text(content, encoding="utf-8")
        result = validate_agents_file(agents)
        assert result.error_count >= 1

    def test_missing_section_returns_error(self, tmp_path: Path) -> None:
        content = VALID_AGENTS_MD.replace("## 🗺️ 位置与职责", "## 🗺️ 错误标题")
        agents = tmp_path / "AGENTS.md"
        agents.write_text(content, encoding="utf-8")
        result = validate_agents_file(agents)
        assert result.error_count >= 1

    def test_unknown_type_is_warning_not_error(self, tmp_path: Path) -> None:
        content = VALID_AGENTS_MD.replace("Type: ModuleNavigator", "Type: WeirdNavigator")
        agents = tmp_path / "AGENTS.md"
        agents.write_text(content, encoding="utf-8")
        result = validate_agents_file(agents)
        # Should still be valid (warning only, no error for bad type)
        assert result.warning_count >= 1
        assert result.error_count == 0

    def test_first_runtime_slice_without_required_vocabulary_warns(self, tmp_path: Path) -> None:
        content = (
            VALID_AGENTS_MD
            + "\n### First runtime slice\n"
            + "- `Multimodal Surface Mesh × Continuity Plane`\n"
        )
        agents = tmp_path / "AGENTS.md"
        agents.write_text(content, encoding="utf-8")

        result = validate_agents_file(agents)

        assert result.is_valid
        warning_messages = [issue.message for issue in result.issues]
        assert any("truth object" in message for message in warning_messages)
        assert any("owner domain" in message for message in warning_messages)
        assert any("blast radius" in message for message in warning_messages)
        assert any("seam rule" in message for message in warning_messages)

    def test_first_runtime_slice_with_required_vocabulary_stays_clean(self, tmp_path: Path) -> None:
        content = (
            VALID_AGENTS_MD
            + "\n### First runtime slice\n"
            + "- slice name: `Multimodal Surface Mesh × Continuity Plane`\n"
            + "- canonical truth objects: `TaskRecord`, `SessionState`\n"
            + "- owner domain: `D-Execution`\n"
            + "- blast radius: `node`\n"
            + "- seam rules: `surface != truth`, `ingress != ownership`\n"
        )
        agents = tmp_path / "AGENTS.md"
        agents.write_text(content, encoding="utf-8")

        result = validate_agents_file(agents)

        assert result.is_valid
        assert result.warning_count == 0

    def test_first_runtime_slice_plan_requires_explicit_value_freeze(self, tmp_path: Path) -> None:
        plan = (
            tmp_path
            / "docs"
            / "25-implementation"
            / "active"
            / "20260327-hive-next-phase-plan.md"
        )
        plan.parent.mkdir(parents=True, exist_ok=True)
        plan.write_text(
            VALID_AGENTS_MD
            + "\n### First runtime slice\n"
            + "- `Multimodal Surface Mesh × Continuity Plane`\n"
            + "- continuity truth object, owner domain, and blast radius stay aligned\n"
            + "- seam rules: `surface != truth`\n",
            encoding="utf-8",
        )

        result = validate_agents_file(plan)

        assert result.is_valid
        warning_messages = [issue.message for issue in result.issues]
        assert any("truth object: value freeze" in message for message in warning_messages)
        assert any("owner domain: value freeze" in message for message in warning_messages)
        assert any("blast radius: value freeze" in message for message in warning_messages)

    def test_first_runtime_slice_plan_with_explicit_value_freeze_stays_clean(
        self, tmp_path: Path
    ) -> None:
        plan = (
            tmp_path
            / "docs"
            / "25-implementation"
            / "active"
            / "20260327-hive-next-phase-plan.md"
        )
        plan.parent.mkdir(parents=True, exist_ok=True)
        plan.write_text(
            VALID_AGENTS_MD
            + "\n### First runtime slice\n"
            + "- slice name: `Multimodal Surface Mesh × Continuity Plane`\n"
            + "- truth objects: `TaskRecord`, `SessionState`\n"
            + "- owner domain: `D-Execution`\n"
            + "- blast radius: `node`\n"
            + "- seam rules: `surface != truth`, `ingress != ownership`\n",
            encoding="utf-8",
        )

        result = validate_agents_file(plan)

        assert result.is_valid
        assert result.warning_count == 0

    def test_all_sections_missing_all_errors_reported(self, tmp_path: Path) -> None:
        """Every missing required section produces one error."""
        from organs.D_Logos.organs.context_compiler import REQUIRED_SECTIONS

        # Content with no sections at all
        minimal = """\
---
Type: ModuleNavigator
Layer: L2
Domain: test
Status: ACTIVE
Updated: 2026-03-07
---

# Just a title, no sections.
"""
        agents = tmp_path / "AGENTS.md"
        agents.write_text(minimal, encoding="utf-8")
        result = validate_agents_file(agents)
        # One error per missing section
        missing_section_errors = [
            i for i in result.issues if "Missing required section" in i.message
        ]
        assert len(missing_section_errors) == len(REQUIRED_SECTIONS)


# ===========================================================================
# parse_agents_file
# ===========================================================================


class TestParseAgentsFile:
    def test_returns_none_for_missing_file(self, tmp_path: Path) -> None:
        result = parse_agents_file(tmp_path / "AGENTS.md")
        assert result is None

    def test_parse_frontmatter(self, tmp_path: Path) -> None:
        agents = tmp_path / "AGENTS.md"
        agents.write_text(VALID_AGENTS_MD, encoding="utf-8")
        ctx = parse_agents_file(agents)
        assert ctx is not None
        assert ctx.frontmatter["Type"] == "ModuleNavigator"
        assert ctx.frontmatter["Layer"] == "L2"
        assert ctx.frontmatter["Domain"] == "test"

    def test_parse_sections(self, tmp_path: Path) -> None:
        agents = tmp_path / "AGENTS.md"
        agents.write_text(VALID_AGENTS_MD, encoding="utf-8")
        ctx = parse_agents_file(agents)
        assert ctx is not None
        assert len(ctx.sections) >= 7

    def test_content_hash_is_16_chars(self, tmp_path: Path) -> None:
        agents = tmp_path / "AGENTS.md"
        agents.write_text(VALID_AGENTS_MD, encoding="utf-8")
        ctx = parse_agents_file(agents)
        assert ctx is not None
        assert len(ctx.content_hash) == 16

    def test_content_hash_changes_on_edit(self, tmp_path: Path) -> None:
        agents = tmp_path / "AGENTS.md"
        agents.write_text(VALID_AGENTS_MD, encoding="utf-8")
        ctx1 = parse_agents_file(agents)
        agents.write_text(VALID_AGENTS_MD + "\n# extra", encoding="utf-8")
        ctx2 = parse_agents_file(agents)
        assert ctx1 is not None and ctx2 is not None
        assert ctx1.content_hash != ctx2.content_hash


# ===========================================================================
# find_missing_contexts
# ===========================================================================


class TestFindMissingContexts:
    def test_empty_root_reports_existing_dirs_only(self, tmp_path: Path) -> None:
        """Only dirs that exist on disk are reported as missing.

        The root entry "." always matches tmp_path itself, so we seed
        AGENTS.md at the root to eliminate that entry, then confirm
        no other non-existent subdirectory is reported.
        """
        # Satisfy the root "." requirement
        (tmp_path / "AGENTS.md").write_text(VALID_AGENTS_MD, encoding="utf-8")
        missing = find_missing_contexts(tmp_path)
        # All reported paths must actually exist (they're just lacking AGENTS.md)
        for p in missing:
            assert p.is_dir(), f"Non-existent directory reported as missing: {p}"

    def test_find_missing_returns_empty_when_all_present(self, tmp_path: Path) -> None:
        from organs.D_Logos.organs.context_compiler import REQUIRED_AGENTS_DIRS

        subset = REQUIRED_AGENTS_DIRS[:3]
        for rel in subset:
            d = tmp_path / rel
            d.mkdir(parents=True, exist_ok=True)
            (d / "AGENTS.md").write_text(VALID_AGENTS_MD, encoding="utf-8")

        missing = find_missing_contexts(tmp_path)
        created = {tmp_path / rel for rel in subset}
        for d in created:
            assert d not in missing

    def test_find_missing_reports_dirs_without_agents_md(self, tmp_path: Path) -> None:
        # Create a dir without AGENTS.md
        d = tmp_path / "nucleus"
        d.mkdir()
        missing = find_missing_contexts(tmp_path)
        assert d in missing

    def test_find_missing_ignores_nonexistent_dirs(self, tmp_path: Path) -> None:
        """Directories that don't exist are not reported as missing."""
        # Satisfy the root "." so it's not in missing
        (tmp_path / "AGENTS.md").write_text(VALID_AGENTS_MD, encoding="utf-8")
        missing = find_missing_contexts(tmp_path)
        # Every item returned must be an existing directory on disk
        for p in missing:
            assert p.is_dir(), f"Non-existent path reported as missing: {p}"


# ===========================================================================
# ValidationResult helpers
# ===========================================================================


class TestValidationResult:
    def test_is_valid_when_no_issues(self) -> None:
        r = ValidationResult()
        assert r.is_valid is True

    def test_is_invalid_when_error_present(self) -> None:
        from organs.D_Logos.organs.context_compiler import ValidationIssue

        r = ValidationResult(issues=[ValidationIssue(Path("x"), "error", "bad")])
        assert r.is_valid is False
        assert r.error_count == 1

    def test_warning_does_not_invalidate(self) -> None:
        from organs.D_Logos.organs.context_compiler import ValidationIssue

        r = ValidationResult(issues=[ValidationIssue(Path("x"), "warning", "note")])
        assert r.is_valid is True
        assert r.warning_count == 1
        assert r.error_count == 0
