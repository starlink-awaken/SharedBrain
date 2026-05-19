from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for rule_validator.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Rule Validator ≡ Validator
# 内涵 ≝ {Rule, Validator}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RuleValidator)}
# 功能 ⊢ {Rule_Validator, Init_Rule, Validate_Validator}
# =============================================================================


"""
规则验证工具 (Rule Validator Enhanced)

基于 architecture-evolution-master-plan-v2.0 中的设计
增强实现: 包含完整的验证功能、YAML frontmatter 解析、错误/警告报告
"""

import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import click
import yaml


class RuleLayer(Enum):
    """规则层级"""

    L0 = "constitution"  # 宪法层 (基因组)
    L1 = "law"  # 法律层
    L2 = "regulation"  # 条例层
    L3 = "guideline"  # 指南层

    @classmethod
    def from_string(cls, value: str) -> RuleLayer | None:
        """从字符串解析层级"""
        if not value:
            return None
        value_lower = str(value).lower()
        if "l0" in value_lower or "constitution" in value_lower:
            return cls.L0
        elif "l1" in value_lower or "law" in value_lower:
            return cls.L1
        elif "l2" in value_lower or "regulation" in value_lower:
            return cls.L2
        elif "l3" in value_lower or "guideline" in value_lower:
            return cls.L3
        return None


class RuleStatus(Enum):
    """规则状态"""

    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"

    @classmethod
    def from_string(cls, value: str) -> RuleStatus | None:
        """从字符串解析状态"""
        if not value:
            return None
        value_upper = str(value).upper()
        if "ACTIVE" in value_upper:
            return cls.ACTIVE
        elif "DEPRECATED" in value_upper:
            return cls.DEPRECATED
        elif "ARCHIVED" in value_upper:
            return cls.ARCHIVED
        return None


class RuleType(Enum):
    """规则类型"""

    AXIOM = "Axiom"
    STANDARD = "Standard"
    PROTOCOL = "Protocol"
    PHILOSOPHY = "Philosophy"
    GUIDELINE = "Guideline"
    LAW = "Law"
    ONTOLOGY = "Ontology"
    META = "Meta-Rules"


@dataclass
class RuleMetadata:
    """规则元数据"""

    path: Path
    layer: RuleLayer | None = None
    status: RuleStatus | None = None
    version: str | None = None
    created: str | None = None
    updated: str | None = None
    sunset: str | None = None
    author: str | None = None
    upstream: str | None = None
    type: str | None = None
    summary: str | None = None
    description: str | None = None
    constraint: str | None = None
    authority: str | None = None
    tags: list[str] = None
    has_frontmatter: bool = False
    errors: list[str] = None
    warnings: list[str] = None

    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []


@dataclass
class ValidationResult:
    """验证结果"""

    valid: bool
    errors: list[str]
    warnings: list[str]
    stats: dict[str, int]
    rules: list[RuleMetadata]


class RuleValidator:
    """规则验证器 - 增强版"""

    def __init__(self, root: Path):
        self.root = root
        self.rules: list[RuleMetadata] = []
        self.rule_ids: set[str] = set()

    def scan_rules(self) -> list[RuleMetadata]:
        """扫描所有规则文件"""
        click.echo("🔍 扫描规则文件...")

        # 扫描 Z-Spore/dna/ (SSOT)
        dna_dir = self.root / "nucleus" / "Z-Spore" / "dna"
        if dna_dir.exists():
            click.echo(f"  扫描 {dna_dir}...")
            for md_file in sorted(dna_dir.glob("*.md")):
                self._scan_single_file(md_file, source="Z-Spore/dna")

        # 扫描 Z-Core/L0-Genome/ (副本)
        genome_dir = self.root / "nucleus" / "Z-Core" / "L0-Genome"
        if genome_dir.exists():
            click.echo(f"  扫描 {genome_dir}...")
            for md_file in sorted(genome_dir.glob("*.md")):
                self._scan_single_file(md_file, source="Z-Core/L0-Genome")

        # 扫描 organs/*/rules/ (域规则)
        organs_dir = self.root / "organs"
        if organs_dir.exists():
            click.echo(f"  扫描 {organs_dir}/*/rules/...")
            for organ_dir in sorted(organs_dir.iterdir()):
                if organ_dir.is_dir():
                    rules_dir = organ_dir / "rules"
                    if rules_dir.exists():
                        for md_file in sorted(rules_dir.glob("*.md")):
                            self._scan_single_file(md_file, source=f"organs/{organ_dir.name}/rules")

        # 扫描其他可能的规则位置
        potential_dirs = [
            self.root / "nucleus" / "Z-Core" / "L2-Law" / "distilled",
            self.root / "docs",
            self.root / "governance",
            self.root / "policy",
        ]

        for potential_dir in potential_dirs:
            if potential_dir.exists():
                click.echo(f"  扫描 {potential_dir}...")
                for md_file in sorted(potential_dir.rglob("*.md")):
                    # 忽略 trash 和归档目录
                    if ".trash" in str(md_file) or "archive" in str(md_file).lower():
                        continue
                    if self._is_rule_file(md_file):
                        self._scan_single_file(md_file, source=str(md_file.parent))

        click.echo(f"✅ 扫描完成: 共 {len(self.rules)} 个规则文件")
        return self.rules

    def _is_rule_file(self, path: Path) -> bool:
        """判断文件是否为规则文件"""
        # 文件名包含关键词或路径结构表明是规则文件
        rule_keywords = [
            "rule",
            "policy",
            "protocol",
            "standard",
            "constraint",
            "governance",
            "law",
            "constitution",
        ]
        path_str = str(path).lower()

        # 检查是否包含规则相关关键词
        for keyword in rule_keywords:
            if keyword in path_str:
                return True

        # 检查是否位于特定规则目录
        path_parts = path.parts
        for part in path_parts:
            if part in ["rules", "policies", "standards", "protocols"]:
                return True

        return False

    def _scan_single_file(self, path: Path, source: str) -> RuleMetadata:
        """扫描单个文件"""
        metadata = RuleMetadata(path=path)

        # 尝试解析 frontmatter
        content = path.read_text(encoding="utf-8")
        frontmatter = self._extract_frontmatter(content)

        if frontmatter:
            metadata.has_frontmatter = True
            self._parse_frontmatter(metadata, frontmatter)
        else:
            metadata.warnings.append("缺少 frontmatter")

        # 验证文件内容
        self._validate_content(metadata, content)

        self.rules.append(metadata)
        return metadata

    def _extract_frontmatter(self, content: str) -> dict | None:
        """提取 YAML frontmatter"""
        # 尝试多种 frontmatter 格式
        patterns = [
            r"^---\s*\n(.*?)\n---\s*\n",  # 标准格式
            r"^---\s*\n(.*?)\n---",  # 结尾无换行
            r"^\s*---\s*\n(.*?)\n---\s*\n",  # 开头有空白
            r"^\s*---yaml\s*\n(.*?)\n---\s*\n",  # 明确标记为 yaml
            r"^\s*---\s*json\s*\n(.*?)\n---\s*\n",  # 明确标记为 json（转换为 YAML）
        ]

        for pattern in patterns:
            match = re.search(pattern, content, re.DOTALL | re.MULTILINE)
            if match:
                try:
                    frontmatter_str = match.group(1)
                    # 预处理常见的 YAML 问题
                    frontmatter_str = self._preprocess_frontmatter(frontmatter_str)
                    result = yaml.safe_load(frontmatter_str)
                    if isinstance(result, dict):
                        return result
                except (yaml.YAMLError, ValueError):
                    continue

        return None

    def _preprocess_frontmatter(self, frontmatter_str: str) -> str:
        """预处理 frontmatter 字符串，修复常见的 YAML 问题"""
        lines = frontmatter_str.split("\n")
        processed_lines = []

        for line in lines:
            # 修复 Owner: @Prime -> Owner: '@Prime'
            if re.match(r"^\s*(Owner|Author):\s*@\w+", line):
                line = re.sub(r"^(Owner|Author):\s*(@\w+)", r"\1: \'\2\'", line)

            # 修复 Constraint: [!!] ... -> Constraint: '[!!] ...'
            elif re.match(r"^\s*Constraint:", line):
                # 如果 Constraint 没有用引号括起来，并且包含 [，整个值用引号括起来
                if ":" in line:
                    parts = line.split(":", 1)
                    if len(parts) == 2:
                        key, value = parts
                        value = value.strip()
                        # 检查是否已经有引号
                        if (
                            value
                            and not (value.startswith("'") and value.endswith("'"))
                            and not (value.startswith('"') and value.endswith('"'))
                        ):
                            # 如果包含 [ 或 ]，必须用引号括起来
                            if "[" in value or "]" in value:
                                line = f"{key}: '{value}'"

            # 修复以特殊字符开头可能导致解析问题的内容
            elif ":" in line and not line.strip().startswith("#"):
                parts = line.split(":", 1)
                if len(parts) == 2:
                    key, value = parts
                    value = value.strip()

                    # 检查值是否包含需要引号的字符
                    if value and (
                        "{" in value
                        or "}" in value
                        or "[" in value
                        or "]" in value
                        or "," in value
                        or ":" in value
                    ):
                        if not (value.startswith("'") and value.endswith("'")) and not (
                            value.startswith('"') and value.endswith('"')
                        ):
                            line = f"{key}: '{value}'"

            processed_lines.append(line)

        return "\n".join(processed_lines)

    def _parse_frontmatter(self, metadata: RuleMetadata, frontmatter: dict):
        """解析 frontmatter"""
        # 验证必填字段
        required_fields = ["Layer", "Status", "Version"]
        for field in required_fields:
            if field not in frontmatter:
                metadata.warnings.append(f"缺少必填字段: {field}")

        # Type
        if "Type" in frontmatter:
            metadata.type = str(frontmatter["Type"])

        # Layer
        if "Layer" in frontmatter:
            layer_str = str(frontmatter["Layer"])
            parsed_layer = RuleLayer.from_string(layer_str)
            if parsed_layer:
                metadata.layer = parsed_layer
            else:
                metadata.warnings.append(f"未知 Layer 值: {layer_str}")

        # Status
        if "Status" in frontmatter:
            status_str = str(frontmatter["Status"])
            parsed_status = RuleStatus.from_string(status_str)
            if parsed_status:
                metadata.status = parsed_status
            else:
                metadata.warnings.append(f"未知 Status 值: {status_str}")

        # Version (验证语义化版本格式)
        if "Version" in frontmatter:
            version_str = str(frontmatter["Version"])
            metadata.version = version_str
            # 简单的语义化版本检查
            if not re.match(r"^\d+\.\d+(\.\d+)?$", version_str):
                metadata.warnings.append(f"Version 格式不规范: {version_str} (建议: 1.0.0)")

        # Created/Updated/Sunset
        if "Created" in frontmatter:
            metadata.created = str(frontmatter["Created"])
        if "Updated" in frontmatter:
            metadata.updated = str(frontmatter["Updated"])
        if "Sunset" in frontmatter:
            metadata.sunset = str(frontmatter["Sunset"])

        # Author/Owner
        if "Owner" in frontmatter:
            metadata.author = str(frontmatter["Owner"])
        elif "Author" in frontmatter:
            metadata.author = str(frontmatter["Author"])

        # Upstream
        if "Upstream" in frontmatter:
            metadata.upstream = str(frontmatter["Upstream"])

        # Authority
        if "Authority" in frontmatter:
            metadata.authority = str(frontmatter["Authority"])

        # Summary and Description
        if "Summary" in frontmatter:
            metadata.summary = str(frontmatter["Summary"])
        if "Description" in frontmatter:
            metadata.description = str(frontmatter["Description"])

        # Constraint
        if "Constraint" in frontmatter:
            metadata.constraint = str(frontmatter["Constraint"])

        # Tags
        if "Tags" in frontmatter and isinstance(frontmatter["Tags"], list):
            metadata.tags = frontmatter["Tags"]
        elif "tags" in frontmatter and isinstance(frontmatter["tags"], list):
            # Handle lowercase tags
            metadata.tags = frontmatter["tags"]

    def _validate_content(self, metadata: RuleMetadata, content: str):
        """验证文件内容"""
        # 检查内容是否为空
        if not content.strip():
            metadata.errors.append("文件内容为空")
            return

        # 检查 frontmatter 之后是否有实际内容
        frontmatter_match = re.search(
            r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL | re.MULTILINE
        )
        if frontmatter_match:
            content_after_frontmatter = content[frontmatter_match.end() :].strip()
            if not content_after_frontmatter:
                metadata.warnings.append("frontmatter 后面没有实际内容")

        # 验证路径命名规范
        filename = metadata.path.name
        if metadata.layer:
            expected_prefix = metadata.layer.name.lower()  # L0 -> l0
            if not filename.startswith(expected_prefix):
                metadata.warnings.append(
                    f"文件名不符合层级命名规范: 应该以 '{expected_prefix}-' 开头"
                )

    def validate_all(self) -> ValidationResult:
        """验证所有规则"""
        click.echo("\n🔍 验证规则...")

        result = ValidationResult(valid=True, errors=[], warnings=[], stats={}, rules=self.rules)

        # 扫描规则
        if not self.rules:
            self.scan_rules()

        # 运行各种验证
        self._validate_classifications(result)
        self._validate_metadata_consistency(result)
        self._validate_dependencies(result)
        self._validate_sunsetting(result)

        # 统计
        stats = {
            "total": len(self.rules),
            "with_frontmatter": sum(1 for r in self.rules if r.has_frontmatter),
            "without_frontmatter": sum(1 for r in self.rules if not r.has_frontmatter),
            "layer_L0": sum(1 for r in self.rules if r.layer == RuleLayer.L0),
            "layer_L1": sum(1 for r in self.rules if r.layer == RuleLayer.L1),
            "layer_L2": sum(1 for r in self.rules if r.layer == RuleLayer.L2),
            "layer_L3": sum(1 for r in self.rules if r.layer == RuleLayer.L3),
            "layer_unknown": sum(1 for r in self.rules if r.layer is None),
            "status_ACTIVE": sum(1 for r in self.rules if r.status == RuleStatus.ACTIVE),
            "status_DEPRECATED": sum(1 for r in self.rules if r.status == RuleStatus.DEPRECATED),
            "status_ARCHIVED": sum(1 for r in self.rules if r.status == RuleStatus.ARCHIVED),
            "status_unknown": sum(1 for r in self.rules if r.status is None),
            "with_errors": sum(1 for r in self.rules if r.errors),
            "with_warnings": sum(1 for r in self.rules if r.warnings),
        }
        result.stats = stats

        # 汇总全局错误和警告
        total_errors = sum(len(r.errors) for r in self.rules)
        total_warnings = sum(len(r.warnings) for r in self.rules)

        if total_errors > 0:
            result.errors.append(f"共 {total_errors} 个错误")
        if total_warnings > 0:
            result.warnings.append(f"共 {total_warnings} 个警告")

        result.valid = total_errors == 0

        return result

    def _validate_classifications(self, result: ValidationResult):
        """验证分类一致性"""
        for rule in self.rules:
            # 检查层级和状态的一致性
            if rule.layer == RuleLayer.L0 and rule.status == RuleStatus.DEPRECATED:
                rule.errors.append("L0 层规则不应被弃用 (只有 @Prime 可以操作 L0)")

            if rule.layer == RuleLayer.L0 and rule.status == RuleStatus.ARCHIVED:
                rule.errors.append("L0 层规则不应被归档 (L0 是基因组，应保持不变)")

    def _validate_metadata_consistency(self, result: ValidationResult):
        """验证元数据一致性"""
        for rule in self.rules:
            # 检查创建日期和更新日期
            if rule.created and rule.updated:
                # 简单验证日期格式（如果存在）
                import datetime

                try:
                    # 尝试解析日期
                    created_date = (
                        datetime.datetime.fromisoformat(rule.created.replace("Z", "+00:00"))
                        if "+" in rule.created or "-" in rule.created
                        else None
                    )
                    updated_date = (
                        datetime.datetime.fromisoformat(rule.updated.replace("Z", "+00:00"))
                        if "+" in rule.updated or "-" in rule.updated
                        else None
                    )

                    if created_date and updated_date and updated_date < created_date:
                        rule.warnings.append("更新日期早于创建日期")
                except ValueError:
                    # 如果日期格式不对，发出警告
                    rule.warnings.append(
                        f"日期格式可能不正确: Created={rule.created}, Updated={rule.updated}"
                    )

    def _validate_dependencies(self, result: ValidationResult):
        """验证依赖关系（简化的实现）"""
        # 这里可以实现更复杂的依赖验证逻辑
        # 暂时只是占位符，可以在后续扩展
        pass

    def _validate_sunsetting(self, result: ValidationResult):
        """验证日落条款"""
        import datetime

        for rule in self.rules:
            if rule.sunset:
                try:
                    # 尝试解析日落日期
                    sunset_date = (
                        datetime.datetime.fromisoformat(rule.sunset.replace("Z", "+00:00"))
                        if "+" in rule.sunset or "-" in rule.sunset
                        else None
                    )
                    if sunset_date and sunset_date < datetime.datetime.now():
                        rule.warnings.append(f"规则已过日落期限: {rule.sunset}")
                except ValueError:
                    rule.warnings.append(f"日落日期格式不正确: {rule.sunset}")

    def print_report(self, result: ValidationResult):
        """打印验证报告"""
        click.echo("\n" + "=" * 80)
        click.echo("规则验证报告 (增强版)")
        click.echo("=" * 80)

        click.echo("\n📊 统计:")
        stats = result.stats
        click.echo(f"  总文件数: {stats['total']}")
        click.echo(f"  有 frontmatter: {stats['with_frontmatter']}")
        click.echo(f"  无 frontmatter: {stats['without_frontmatter']}")
        click.echo(f"  有错误: {stats['with_errors']}")
        click.echo(f"  有警告: {stats['with_warnings']}")

        click.echo("\n📁 层级分布:")
        click.echo(f"  L0 (宪法): {stats['layer_L0']}")
        click.echo(f"  L1 (法律): {stats['layer_L1']}")
        click.echo(f"  L2 (条例): {stats['layer_L2']}")
        click.echo(f"  L3 (指南): {stats['layer_L3']}")
        click.echo(f"  未知: {stats['layer_unknown']}")

        click.echo("\n🏷️  状态分布:")
        click.echo(f"  ACTIVE: {stats['status_ACTIVE']}")
        click.echo(f"  DEPRECATED: {stats['status_DEPRECATED']}")
        click.echo(f"  ARCHIVED: {stats['status_ARCHIVED']}")
        click.echo(f"  未知: {stats['status_unknown']}")

        if result.errors:
            click.echo(f"\n❌ 全局错误 ({len(result.errors)}):")
            for error in result.errors:
                click.echo(f"  - {error}")

        if result.warnings:
            click.echo(f"\n⚠️  全局警告 ({len(result.warnings)}):")
            for warning in result.warnings:
                click.echo(f"  - {warning}")

        # 详细的规则级错误和警告
        rules_with_issues = [r for r in self.rules if r.errors or r.warnings]
        if rules_with_issues:
            click.echo(f"\n📝 详细问题 (共 {len(rules_with_issues)} 个规则有问题):")
            for rule in rules_with_issues:
                click.echo(f"\n  📄 {rule.path}:")

                for error in rule.errors:
                    click.echo(f"    ❌ 错误: {error}")
                for warning in rule.warnings:
                    click.echo(f"    ⚠️  警告: {warning}")

        if result.valid:
            click.echo(f"\n✅ 验证通过 ({stats['total']} 个规则)")
        else:
            click.echo(f"\n❌ 验证失败: {len([r for r in self.rules if r.errors])} 个规则有错误")

    def generate_inventory(self, output_path: Path):
        """生成规则清单"""
        click.echo(f"\n📝 生成规则清单: {output_path}")

        lines = []
        lines.append("# 规则清单 (增强版)")
        lines.append("")
        lines.append("| 文件名 | 层级 | 状态 | 版本 | 作者 | 创建日期 | 更新日期 |")
        lines.append("|--------|------|------|------|------|----------|----------|")

        for rule in self.rules:
            layer_str = rule.layer.name if rule.layer else "-"
            status_str = rule.status.value if rule.status else "-"
            version_str = rule.version or "-"
            author_str = rule.author or "-"
            created_str = rule.created or "-"
            updated_str = rule.updated or "-"

            filename = rule.path.name
            lines.append(
                f"| {filename} | {layer_str} | {status_str} | {version_str} | {author_str} | {created_str} | {updated_str} |"
            )

        output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        click.echo(f"✅ 规则清单已生成: {output_path}")

    def export_validation_results(self, output_path: Path):
        """导出详细的验证结果到 JSON"""
        import json
        from datetime import datetime

        click.echo(f"\n📦 导出验证结果: {output_path}")

        # 将验证结果转换为可序列化的格式
        results_data = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_rules": len(self.rules),
                "valid": sum(1 for r in self.rules if not r.errors),
                "invalid": sum(1 for r in self.rules if r.errors),
                "with_warnings": sum(1 for r in self.rules if r.warnings),
            },
            "detailed_results": [
                {
                    "path": str(rule.path),
                    "has_frontmatter": rule.has_frontmatter,
                    "layer": rule.layer.name if rule.layer else None,
                    "status": rule.status.value if rule.status else None,
                    "version": rule.version,
                    "author": rule.author,
                    "errors": rule.errors,
                    "warnings": rule.warnings,
                }
                for rule in self.rules
            ],
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(results_data, f, indent=2, ensure_ascii=False)

        click.echo(f"✅ 验证结果已导出: {output_path}")


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="规则验证工具 (Rule Validator Enhanced)")
    parser.add_argument("--scan", action="store_true", help="扫描规则文件")
    parser.add_argument("--validate", action="store_true", help="验证规则")
    parser.add_argument("--inventory", type=str, help="生成规则清单到指定文件")
    parser.add_argument("--export-results", type=str, help="导出验证结果到 JSON 文件")
    parser.add_argument("--root", type=str, default=".", help="项目根目录")

    args = parser.parse_args()

    root = Path(args.root).resolve()
    validator = RuleValidator(root)

    if args.scan or args.validate:
        validator.scan_rules()

        if args.validate:
            result = validator.validate_all()
            validator.print_report(result)

    if args.inventory:
        if not validator.rules:
            validator.scan_rules()
        validator.generate_inventory(Path(args.inventory))

    if args.export_results:
        if not validator.rules:
            validator.scan_rules()
        validator.export_validation_results(Path(args.export_results))

    if not any([args.scan, args.validate, args.inventory, args.export_results]):
        # 默认: 扫描 + 验证 + 生成清单 + 导出结果
        validator.scan_rules()
        result = validator.validate_all()
        validator.print_report(result)

        # 生成清单到 docs
        inventory_path = (
            root
            / "docs"
            / "25-implementation"
            / "active"
            / "20260303-architecture-evolution-execution-plan"
            / "rule-inventory-enhanced.md"
        )
        inventory_path.parent.mkdir(parents=True, exist_ok=True)
        validator.generate_inventory(inventory_path)

        # 导出详细验证结果
        results_path = (
            root
            / "docs"
            / "25-implementation"
            / "active"
            / "20260303-architecture-evolution-execution-plan"
            / "rule-validation-results.json"
        )
        validator.export_validation_results(results_path)


if __name__ == "__main__":
    main()
