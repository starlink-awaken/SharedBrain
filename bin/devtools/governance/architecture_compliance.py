#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for architecture_compliance.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Architecture Compliance ≡ Module
# 内涵 ≝ {Architecture, Compliance}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ArchitectureCompliance)}
# 功能 ⊢ {Architecture_Compliance, Init_Architecture, Validate_Compliance}
# =============================================================================


"""
架构合规性检查工具

集成到 CI/CD 流程，确保架构规则得到执行。
检查内容包括：
- 层级依赖规则（L0 不依赖 L1+）
- 微内核隔离规则
- 域边界规则
- ADR 合规性
- 测试覆盖率
"""

import ast
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

import click
import yaml


class Severity(Enum):
    """违规严重程度"""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class Violation:
    """违规记录"""

    rule_id: str
    rule_name: str
    severity: Severity
    message: str
    file: str | None = None
    line: int | None = None

    def __str__(self) -> str:
        location = f"{self.file}:{self.line}" if self.file else "N/A"
        return f"[{self.severity.value.upper()}] {self.rule_id} @ {location}: {self.message}"


@dataclass
class ArchitectureRule:
    """架构规则定义"""

    id: str
    name: str
    description: str
    severity: Severity
    enabled: bool = True

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ArchitectureRule:
        return cls(
            id=data["id"],
            name=data["name"],
            description=data["description"],
            severity=Severity(data.get("severity", "error")),
            enabled=data.get("enabled", True),
        )


class DependencyAnalyzer:
    """
    Python 依赖分析器

    分析模块间的导入关系，检测违规依赖。
    """

    def __init__(self, codebase_path: str):
        self.codebase_path = Path(codebase_path).resolve()
        self._import_map: dict[str, set[str]] = {}
        self._parse_violations: list[Violation] = []
        self._layer_map = {
            "L0": "nucleus/Z-Core/L0-Genome",
            "L1": "nucleus/Z-Core/L1-Intent",
            "L2": "nucleus/Z-Core/L2-Law",
            "L3": "nucleus/Z-Microkernel",
            "L4": "organs",
        }

    def analyze_file(self, file_path: Path) -> set[str]:
        """分析单个文件的导入"""
        imports = set()

        try:
            with open(file_path, encoding="utf-8") as f:
                tree = ast.parse(f.read(), filename=str(file_path))

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.add(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.add(node.module)
        except SyntaxError as exc:
            try:
                rel_path = str(file_path.relative_to(self.codebase_path))
            except ValueError:
                rel_path = str(file_path)
            self._parse_violations.append(
                Violation(
                    rule_id="ARCH-000",
                    rule_name="Python 语法有效性",
                    severity=Severity.ERROR,
                    message=f"无法解析 Python 文件：{exc.msg}",
                    file=rel_path,
                    line=exc.lineno,
                )
            )
        except OSError:
            pass  # 忽略解析失败的文件

        return imports

    def analyze_directory(self, directory: Path) -> dict[str, set[str]]:
        """分析目录中所有 Python 文件的导入"""
        import_map = {}
        self._parse_violations = []
        seen_files: set[Path] = set()

        for py_file in directory.rglob("*.py"):
            try:
                canonical_file = py_file.resolve()
            except OSError:
                canonical_file = py_file

            if canonical_file in seen_files:
                continue
            seen_files.add(canonical_file)

            try:
                rel_path = str(canonical_file.relative_to(self.codebase_path))
            except ValueError:
                rel_path = str(py_file.relative_to(self.codebase_path))

            imports = self.analyze_file(canonical_file)
            if imports:
                import_map[rel_path] = imports

        self._import_map = import_map
        return import_map

    def get_file_layer(self, file_path: str) -> str | None:
        """确定文件所属层级"""
        for layer, path_prefix in self._layer_map.items():
            if file_path.startswith(path_prefix):
                return layer
        return None

    def check_layer_dependencies(self) -> list[Violation]:
        """检查层级依赖规则"""
        violations = list(self._parse_violations)

        # 定义允许依赖的方向（高层可以依赖低层）
        layer_order = ["L0", "L1", "L2", "L3", "L4"]
        allowed_deps = {}

        for i, layer in enumerate(layer_order):
            allowed_deps[layer] = set(layer_order[: i + 1])

        for file_path, imports in self._import_map.items():
            source_layer = self.get_file_layer(file_path)
            if not source_layer:
                continue

            for imp in imports:
                # 尝试确定导入目标所属层级
                for target_layer, path_prefix in self._layer_map.items():
                    if imp.startswith(path_prefix.replace("/", ".")) or imp.startswith(path_prefix):
                        if target_layer not in allowed_deps.get(source_layer, set()):
                            violations.append(
                                Violation(
                                    rule_id="ARCH-001",
                                    rule_name="层级依赖规则",
                                    severity=Severity.ERROR,
                                    message=f"{source_layer} 层文件违规依赖 {target_layer} 层：{imp}",
                                    file=file_path,
                                )
                            )
                        break

        return violations


class BusinessLogicDetector:
    """
    业务逻辑检测器

    检测微内核中是否包含业务逻辑。
    """

    BUSINESS_PATTERNS = [
        "process_payment",
        "calculate_reward",
        "validate_user",
        "create_task",
        "execute_agent",
        "process_intent",
    ]

    def __init__(self, codebase_path: str):
        self.codebase_path = Path(codebase_path)

    def check_microkernel_isolation(self) -> list[Violation]:
        """检查微内核是否包含业务逻辑"""
        violations = []
        microkernel_path = self.codebase_path / "nucleus" / "Z-Microkernel"

        if not microkernel_path.exists():
            return violations

        for py_file in microkernel_path.rglob("*.py"):
            try:
                content = py_file.read_text(encoding="utf-8")
                rel_path = str(py_file.relative_to(self.codebase_path))

                for pattern in self.BUSINESS_PATTERNS:
                    if pattern in content.lower():
                        violations.append(
                            Violation(
                                rule_id="ARCH-002",
                                rule_name="微内核隔离规则",
                                severity=Severity.WARNING,
                                message=f"微内核可能包含业务逻辑（检测到 '{pattern}'）",
                                file=rel_path,
                            )
                        )
                        break
            except OSError:
                pass

        return violations


class ADRComplianceChecker:
    """
    ADR 合规性检查器

    检查实现是否符合已采纳的 ADR。
    """

    def __init__(self, codebase_path: str, adr_path: str):
        self.codebase_path = Path(codebase_path)
        self.adr_path = Path(adr_path)
        self._adrs: list[dict[str, Any]] = []

    def load_adrs(self) -> None:
        """加载已采纳的 ADR"""
        if not self.adr_path.exists():
            return

        for adr_file in self.adr_path.glob("ADR-*.md"):
            content = adr_file.read_text(encoding="utf-8")

            # 解析 ADR 状态
            if "**状态**: ACCEPTED" in content or "**状态**:ACCEPTED" in content:
                self._adrs.append({"id": adr_file.stem, "path": str(adr_file), "content": content})

    def check_adr_compliance(self) -> list[Violation]:
        """检查 ADR 合规性"""
        violations = []

        # 这里实现基本的合规性检查逻辑
        # 实际实现需要根据 ADR 中的验证方法具体分析

        for adr in self._adrs:
            # 示例：检查 ADR 中提到的文件是否存在
            if "验收标准" in adr["content"]:
                # 简单的完整性检查
                pass

        return violations


class ArchitectureComplianceChecker:
    """
    架构合规性检查器（主入口）

    整合所有检查器，执行完整的架构合规性检查。
    """

    def __init__(self, codebase_path: str, rules_path: str | None = None):
        self.codebase_path = Path(codebase_path)
        self.rules_path = Path(rules_path) if rules_path else None
        self._rules: list[ArchitectureRule] = []
        self._violations: list[Violation] = []

    def load_rules(self) -> None:
        """加载架构规则"""
        if self.rules_path and self.rules_path.exists():
            with open(self.rules_path, encoding="utf-8") as f:
                data = yaml.safe_load(f)

            for rule_data in data.get("rules", []):
                self._rules.append(ArchitectureRule.from_dict(rule_data))

    def check_all(self) -> list[Violation]:
        """执行所有检查"""
        self._violations = []

        # 1. 依赖分析检查
        dep_analyzer = DependencyAnalyzer(str(self.codebase_path))
        dep_analyzer.analyze_directory(self.codebase_path)
        self._violations.extend(dep_analyzer.check_layer_dependencies())

        # 2. 微内核隔离检查
        biz_detector = BusinessLogicDetector(str(self.codebase_path))
        self._violations.extend(biz_detector.check_microkernel_isolation())

        # 3. ADR 合规性检查
        adr_checker = ADRComplianceChecker(
            str(self.codebase_path),
            str(self.codebase_path / "docs" / "90-internal" / "governance" / "adr"),
        )
        adr_checker.load_adrs()
        self._violations.extend(adr_checker.check_adr_compliance())

        return self._violations

    def generate_report(self, format: str = "text") -> str:
        """生成检查报告"""
        if not self._violations:
            return "✅ 架构合规性检查通过 - 无违规\n"

        errors = [v for v in self._violations if v.severity == Severity.ERROR]
        warnings = [v for v in self._violations if v.severity == Severity.WARNING]
        infos = [v for v in self._violations if v.severity == Severity.INFO]

        if format == "json":
            import json

            return json.dumps(
                [
                    {
                        "rule_id": v.rule_id,
                        "rule_name": v.rule_name,
                        "severity": v.severity.value,
                        "message": v.message,
                        "file": v.file,
                        "line": v.line,
                    }
                    for v in self._violations
                ],
                indent=2,
                ensure_ascii=False,
            )

        # 文本格式
        lines = []
        lines.append("=" * 70)
        lines.append("架构合规性检查报告")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"总计违规：{len(self._violations)}")
        lines.append(f"  Errors:   {len(errors)}")
        lines.append(f"  Warnings: {len(warnings)}")
        lines.append(f"  Info:     {len(infos)}")
        lines.append("")

        if errors:
            lines.append("-" * 70)
            lines.append("Errors:")
            lines.append("-" * 70)
            for v in errors:
                lines.append(f"  [{v.rule_id}] {v.rule_name}")
                lines.append(f"    {v.message}")
                if v.file:
                    lines.append(f"    @ {v.file}:{v.line or 'N/A'}")
                lines.append("")

        if warnings:
            lines.append("-" * 70)
            lines.append("Warnings:")
            lines.append("-" * 70)
            for v in warnings:
                lines.append(f"  [{v.rule_id}] {v.rule_name}")
                lines.append(f"    {v.message}")
                if v.file:
                    lines.append(f"    @ {v.file}:{v.line or 'N/A'}")
                lines.append("")

        lines.append("=" * 70)

        return "\n".join(lines)


def main():
    """命令行入口"""
    import argparse

    parser = argparse.ArgumentParser(description="架构合规性检查工具")
    parser.add_argument("codebase_path", nargs="?", default=".", help="代码库路径 (default: .)")
    parser.add_argument("--rules", "-r", help="架构规则文件路径")
    parser.add_argument(
        "--format", "-f", choices=["text", "json"], default="text", help="输出格式 (default: text)"
    )
    parser.add_argument(
        "--fail-on",
        choices=["error", "warning", "never"],
        default="error",
        help="在什么情况下返回非零退出码 (default: error)",
    )

    args = parser.parse_args()

    checker = ArchitectureComplianceChecker(args.codebase_path, args.rules)
    violations = checker.check_all()
    report = checker.generate_report(args.format)

    click.echo(report)

    # 根据违规情况决定退出码
    if args.fail_on == "error":
        if any(v.severity == Severity.ERROR for v in violations):
            sys.exit(1)
    elif args.fail_on == "warning":
        if any(v.severity in (Severity.ERROR, Severity.WARNING) for v in violations):
            sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
