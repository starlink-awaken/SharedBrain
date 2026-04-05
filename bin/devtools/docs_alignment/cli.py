#!/usr/bin/env python3
"""
---
Type: Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for cli.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cli ≡ CLI
# 内涵 ≝ {Cli}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Cli)}
# 功能 ⊢ {Init_Cli, Execute_Cli, Validate_Cli}
# =============================================================================


"""文档对齐 CLI 工具 - O6 战役

Usage:
    python -m bin.devtools.docs_alignment.cli scan          # 扫描文档和代码
    python -m bin.devtools.docs_alignment.cli diff          # 生成差异报告
    python -m bin.devtools.docs_alignment.cli report        # 生成人类可读报告
    python -m bin.devtools.docs_alignment.cli fix           # 自动修复
    python -m bin.devtools.docs_alignment.cli verify        # CI 验证模式
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import click

# [PB-5] # [PB-5] sys.path.insert removed. Use PYTHONPATH=. or bin/bos to run.


def _load_docs_alignment_components():
    """Support both `python -m bin.devtools.docs_alignment.cli` and direct script execution."""
    try:
        from .diff_analyzer import DiffAnalyzer
        from .doc_extractor import DocStatementExtractor
        from .impl_scanner import ImplementationScanner
    except ImportError:
        from diff_analyzer import DiffAnalyzer
        from doc_extractor import DocStatementExtractor
        from impl_scanner import ImplementationScanner

    return DiffAnalyzer, DocStatementExtractor, ImplementationScanner


def main():
    parser = argparse.ArgumentParser(
        description="文档 - 实现对齐工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python -m bin.devtools.docs_alignment.cli scan --docs docs --code organs
    python -m bin.devtools.docs_alignment.cli diff --output diff-report.json
    python -m bin.devtools.docs_alignment.cli report --input diff-report.json --format markdown
    python -m bin.devtools.docs_alignment.cli verify --threshold 90 --fail-on type_b
        """,
    )
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # scan 命令
    scan_parser = subparsers.add_parser("scan", help="扫描文档和代码")
    scan_parser.add_argument("--docs", type=str, default="docs", help="文档目录 (默认：docs)")
    scan_parser.add_argument("--code", type=str, default=".", help="代码目录 (默认：.)")
    scan_parser.add_argument("--output", type=str, default="output", help="输出目录 (默认：output)")
    scan_parser.add_argument("--skip-code", action="store_true", help="跳过代码扫描，只扫描文档")
    scan_parser.add_argument("--skip-docs", action="store_true", help="跳过文档扫描，只扫描代码")

    # diff 命令
    diff_parser = subparsers.add_parser("diff", help="生成差异报告")
    diff_parser.add_argument("--doc-ast", type=str, help="文档 AST 文件路径")
    diff_parser.add_argument("--impl-manifest", type=str, help="实现清单文件路径")
    diff_parser.add_argument(
        "--output", type=str, default="diff-report.json", help="输出文件 (默认：diff-report.json)"
    )

    # report 命令
    report_parser = subparsers.add_parser("report", help="生成人类可读报告")
    report_parser.add_argument("--input", type=str, required=True, help="差异报告 JSON 文件")
    report_parser.add_argument(
        "--output", type=str, default="diff-report.md", help="输出 Markdown 文件"
    )
    report_parser.add_argument(
        "--format",
        choices=["markdown", "html", "json"],
        default="markdown",
        help="输出格式 (默认：markdown)",
    )

    # fix 命令
    fix_parser = subparsers.add_parser("fix", help="自动修复差异")
    fix_parser.add_argument("--input", type=str, required=True, help="差异报告 JSON 文件")
    fix_parser.add_argument(
        "--type", choices=["A", "B", "C", "D", "all"], default="A", help="修复的差异类型 (默认：A)"
    )
    fix_parser.add_argument("--dry-run", action="store_true", help="试运行，不实际修改")
    fix_parser.add_argument("--yes", "-y", action="store_true", help="自动确认所有操作")

    # verify 命令 (CI 模式)
    verify_parser = subparsers.add_parser("verify", help="CI 验证模式")
    verify_parser.add_argument("--threshold", type=int, default=90, help="对齐率阈值 (默认：90%%)")
    verify_parser.add_argument(
        "--fail-on",
        choices=["any", "type_b", "type_d"],
        default="type_b",
        help="失败条件 (默认：type_b)",
    )
    verify_parser.add_argument("--input", type=str, help="差异报告 JSON 文件 (如不提供则重新扫描)")
    verify_parser.add_argument(
        "--output", type=str, default="verify-result.json", help="验证结果输出"
    )

    args = parser.parse_args()

    if args.command == "scan":
        run_scan(args)
    elif args.command == "diff":
        run_diff(args)
    elif args.command == "report":
        run_report(args)
    elif args.command == "fix":
        run_fix(args)
    elif args.command == "verify":
        run_verify(args)
    else:
        parser.print_help()
        sys.exit(1)


def run_scan(args):
    """运行扫描"""
    _, DocStatementExtractor, ImplementationScanner = _load_docs_alignment_components()

    docs_dir = Path(args.docs)
    code_dir = Path(args.code)
    output_dir = Path(args.output)

    output_dir.mkdir(parents=True, exist_ok=True)

    if not args.skip_docs:
        click.echo(f"\n📄 扫描文档目录：{docs_dir}")
        doc_extractor = DocStatementExtractor()
        doc_extractor.extract_from_directory(docs_dir)
        doc_extractor.export_ast(output_dir / "doc-ast.json")
        click.echo(f"  文档 AST: {output_dir / 'doc-ast.json'}")
    else:
        click.echo("\n⏭️  跳过文档扫描")

    if not args.skip_code:
        click.echo(f"\n🔍 扫描代码目录：{code_dir}")
        impl_scanner = ImplementationScanner(code_dir)
        impl_scanner.scan()
        impl_scanner.export_manifest(output_dir / "impl-manifest.json")
        click.echo(f"  实现清单：{output_dir / 'impl-manifest.json'}")
    else:
        click.echo("\n⏭️  跳过代码扫描")

    click.echo("\n✅ 扫描完成")


def run_diff(args):
    """运行差异分析"""
    DiffAnalyzer, _, _ = _load_docs_alignment_components()

    doc_ast = Path(args.doc_ast) if args.doc_ast else Path("output/doc-ast.json")
    impl_manifest = (
        Path(args.impl_manifest) if args.impl_manifest else Path("output/impl-manifest.json")
    )
    output = Path(args.output)

    if not doc_ast.exists():
        click.echo(f"错误：文档 AST 文件不存在：{doc_ast}")
        click.echo("请先运行：python -m bin.devtools.docs_alignment.cli scan")
        sys.exit(1)

    if not impl_manifest.exists():
        click.echo(f"错误：实现清单文件不存在：{impl_manifest}")
        click.echo("请先运行：python -m bin.devtools.docs_alignment.cli scan")
        sys.exit(1)

    analyzer = DiffAnalyzer()
    report = analyzer.analyze(doc_ast, impl_manifest)
    analyzer.export_report(report, output)

    alignment_rate = report.matched_count / max(1, report.total_declarations) * 100

    click.echo("\n✅ 差异分析完成:")
    click.echo(f"  对齐率：{alignment_rate:.1f}%")
    click.echo(
        f"  差异分布：A={report.diff_type_a}, B={report.diff_type_b}, "
        f"C={report.diff_type_c}, D={report.diff_type_d}"
    )
    click.echo(f"  报告：{output}")


def run_report(args):
    """生成人类可读报告"""
    input_path = Path(args.input)
    output = Path(args.output)

    if not input_path.exists():
        click.echo(f"错误：输入文件不存在：{input_path}")
        sys.exit(1)

    with open(input_path, encoding="utf-8") as f:
        data = json.load(f)

    if args.format == "markdown":
        markdown = generate_markdown_report(data)
        output.write_text(markdown, encoding="utf-8")
    elif args.format == "html":
        html = generate_html_report(data)
        output.write_text(html, encoding="utf-8")
    elif args.format == "json":
        output.write_text(json.dumps(data, indent=2, ensure_ascii=False))

    click.echo(f"✅ 报告已生成：{output}")


def run_fix(args):
    """自动修复"""
    input_path = Path(args.input)

    if not input_path.exists():
        click.echo(f"错误：输入文件不存在：{input_path}")
        sys.exit(1)

    with open(input_path, encoding="utf-8") as f:
        data = json.load(f)

    diff_type = args.type
    dry_run = args.dry_run
    auto_confirm = args.yes

    # 筛选需要修复的项目
    to_fix = [
        rec
        for rec in data.get("recommendations", [])
        if diff_type == "all" or rec["diff_type"] == f"type_{diff_type.lower()}"
    ]

    if not to_fix:
        click.echo("无需修复的项目")
        return

    click.echo(f"发现 {len(to_fix)} 个需要修复的项目:")
    for rec in to_fix:
        click.echo(f"  - {rec['declaration_name']}: {rec['action']} ({rec['diff_type']})")

    if not auto_confirm and not dry_run:
        confirm = input("\n确认执行修复？[y/N]: ")
        if confirm.lower() != "y":
            click.echo("已取消")
            return

    # 执行修复
    fixed_count = 0
    for rec in to_fix:
        if dry_run:
            click.echo(f"  [DRY RUN] 修复 {rec['declaration_name']}")
        else:
            success = apply_fix(rec)
            if success:
                fixed_count += 1
                click.echo(f"  ✅ 修复 {rec['declaration_name']}")
            else:
                click.echo(f"  ❌ 修复失败 {rec['declaration_name']}")

    click.echo(f"\n修复完成：{fixed_count}/{len(to_fix)}")


def run_verify(args):
    """CI 验证模式"""
    DiffAnalyzer, DocStatementExtractor, ImplementationScanner = _load_docs_alignment_components()

    # 如果提供了输入文件，直接使用
    if args.input and Path(args.input).exists():
        with open(args.input, encoding="utf-8") as f:
            data = json.load(f)
        summary = data["summary"]
    else:
        # 否则重新扫描和分析
        click.echo("🔍 运行扫描...")
        output_dir = Path(".doc-alignment-output")
        output_dir.mkdir(parents=True, exist_ok=True)

        # 扫描文档
        doc_extractor = DocStatementExtractor()
        doc_extractor.extract_from_directory(Path("docs"))
        doc_extractor.export_ast(output_dir / "doc-ast.json")

        # 扫描代码
        impl_scanner = ImplementationScanner(Path("."))
        impl_scanner.scan()
        impl_scanner.export_manifest(output_dir / "impl-manifest.json")

        # 分析差异
        analyzer = DiffAnalyzer()
        report = analyzer.analyze(output_dir / "doc-ast.json", output_dir / "impl-manifest.json")
        analyzer.export_report(report, output_dir / "diff-report.json")

        summary = {
            "total_declarations": report.total_declarations,
            "total_entities": report.total_entities,
            "matched": report.matched_count,
            "unmatched_doc": report.unmatched_doc_count,
            "diff_type_a": report.diff_type_a,
            "diff_type_b": report.diff_type_b,
            "diff_type_c": report.diff_type_c,
            "diff_type_d": report.diff_type_d,
            "total_diffs": report.diff_type_a
            + report.diff_type_b
            + report.diff_type_c
            + report.diff_type_d,
            "alignment_rate": f"{(report.matched_count / max(1, report.total_declarations) * 100):.1f}%",
        }

    threshold = args.threshold
    alignment_rate_value = float(summary["alignment_rate"].rstrip("%"))

    # 检查对齐率
    if alignment_rate_value < threshold:
        click.echo(f"❌ 验证失败：对齐率 {summary['alignment_rate']}% < 阈值 {threshold}%")
        sys.exit(1)

    # 检查失败条件
    fail_on = args.fail_on
    if fail_on == "any" and summary["total_diffs"] > 0:
        click.echo(f"❌ 验证失败：发现 {summary['total_diffs']} 个差异")
        sys.exit(1)
    elif fail_on == "type_b" and summary["diff_type_b"] > 0:
        click.echo(f"❌ 验证失败：发现 {summary['diff_type_b']} 个 Type B 差异 (实现缺失)")
        sys.exit(1)
    elif fail_on == "type_d" and summary["diff_type_d"] > 0:
        click.echo(f"❌ 验证失败：发现 {summary['diff_type_d']} 个 Type D 差异 (实现偏差)")
        sys.exit(1)

    click.echo(f"✅ 验证通过：对齐率 {summary['alignment_rate']}%")

    # 输出结果
    output_path = Path(args.output)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)


def generate_markdown_report(data: dict) -> str:
    """生成 Markdown 报告"""
    summary = data["summary"]
    recommendations = data.get("recommendations", [])

    lines = [
        "# 文档 - 实现对齐差异报告",
        "",
        "## 总览",
        "",
        f"- **对齐率**: {summary['alignment_rate']}",
        f"- **文档声明**: {summary['total_declarations']}",
        f"- **代码实体**: {summary['total_entities']}",
        f"- **已匹配**: {summary['matched']}",
        f"- **未匹配文档**: {summary['unmatched_doc']}",
        "",
        "## 差异分布",
        "",
        "| 类型 | 描述 | 数量 |",
        "|------|------|------|",
        f"| Type A | 文档过时，实现已变更 | {summary['diff_type_a']} |",
        f"| Type B | 实现缺失，文档有定义 | {summary['diff_type_b']} |",
        f"| Type C | 文档错误，需重新描述 | {summary['diff_type_c']} |",
        f"| Type D | 实现偏差，需重构代码 | {summary['diff_type_d']} |",
        "",
        "## 修复建议",
        "",
    ]

    # 按优先级排序
    sorted_recs = sorted(
        recommendations, key=lambda x: {"P0": 0, "P1": 1, "P2": 2}.get(x.get("priority", "P2"), 99)
    )

    for rec in sorted_recs:
        lines.extend(
            [
                f"### {rec['declaration_name']}",
                "",
                f"- **类型**: {rec['diff_type']}",
                f"- **优先级**: {rec.get('priority', 'N/A')}",
                f"- **操作**: {rec['action']}",
                f"- **位置**: {rec['source']}:{rec['line']}",
                f"- **描述**: {rec['description']}",
                "",
            ]
        )

    return "\n".join(lines)


def generate_html_report(data: dict) -> str:
    """生成 HTML 报告"""
    summary = data["summary"]

    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>文档 - 实现对齐差异报告</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1 {{ color: #333; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #4CAF50; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
        .summary {{ background: #f9f9f9; padding: 20px; border-radius: 5px; }}
    </style>
</head>
<body>
    <h1>文档 - 实现对齐差异报告</h1>
    <div class="summary">
        <h2>总览</h2>
        <p><strong>对齐率</strong>: {summary["alignment_rate"]}</p>
        <p><strong>文档声明</strong>: {summary["total_declarations"]}</p>
        <p><strong>代码实体</strong>: {summary["total_entities"]}</p>
        <p><strong>已匹配</strong>: {summary["matched"]}</p>
        <p><strong>未匹配文档</strong>: {summary["unmatched_doc"]}</p>
    </div>
    <h2>差异分布</h2>
    <table>
        <tr><th>类型</th><th>描述</th><th>数量</th></tr>
        <tr><td>Type A</td><td>文档过时，实现已变更</td><td>{summary["diff_type_a"]}</td></tr>
        <tr><td>Type B</td><td>实现缺失，文档有定义</td><td>{summary["diff_type_b"]}</td></tr>
        <tr><td>Type C</td><td>文档错误，需重新描述</td><td>{summary["diff_type_c"]}</td></tr>
        <tr><td>Type D</td><td>实现偏差，需重构代码</td><td>{summary["diff_type_d"]}</td></tr>
    </table>
</body>
</html>
"""
    return html


def apply_fix(rec: dict) -> bool:
    """应用修复"""
    diff_type = rec["diff_type"]

    if diff_type == "type_a":
        return fix_type_a(rec)
    elif diff_type == "type_c":
        return fix_type_c(rec)
    elif diff_type == "type_b":
        return False  # 需要人工介入
    elif diff_type == "type_d":
        return False  # 需要人工介入

    return False


def fix_type_a(rec: dict) -> bool:
    """修复 Type A 差异 (更新文档 from code implementation)"""
    source_file = Path(rec["source"])
    if not source_file.exists():
        return False

    # Verify the source file is readable
    try:
        source_file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False

    # Extract the declaration info from the diff record
    declaration_name = rec.get("declaration_name", "")
    doc_file = rec.get("doc_file") or rec.get("doc_source")
    if not doc_file:
        return False

    doc_path = Path(doc_file)
    if not doc_path.exists():
        return False

    try:
        doc_content = doc_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False

    # Insert a revision marker at the top of the document to flag staleness
    revision_marker = (
        f"\n> ⚠️ **AUTO-UPDATE NOTICE** ({datetime.now().strftime('%Y-%m-%d')}): "
        f"Documentation for `{declaration_name}` may be stale. "
        f"Source changed at `{source_file}`. Please review and update.\n"
    )

    # Insert after frontmatter if present, otherwise at the top
    if doc_content.lstrip().startswith("---"):
        # Find closing ---
        second_delim = doc_content.find("---", doc_content.find("---") + 3)
        if second_delim != -1:
            insert_pos = doc_content.index("\n", second_delim) + 1
            doc_content = doc_content[:insert_pos] + revision_marker + doc_content[insert_pos:]
        else:
            doc_content = revision_marker + doc_content
    else:
        doc_content = revision_marker + doc_content

    doc_path.write_text(doc_content, encoding="utf-8")
    return True


def fix_type_c(rec: dict) -> bool:
    """修复 Type C 差异 (标记文档为待修正)"""
    source_file = Path(rec["source"])
    if not source_file.exists():
        return False

    declaration_name = rec.get("declaration_name", "")
    doc_file = rec.get("doc_file") or rec.get("doc_source")
    if not doc_file:
        return False

    doc_path = Path(doc_file)
    if not doc_path.exists():
        return False

    try:
        doc_content = doc_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False

    # Add a pending-revision marker
    revision_tag = (
        f"\n> 🔴 **PENDING REVISION** ({datetime.now().strftime('%Y-%m-%d')}): "
        f"Documentation for `{declaration_name}` contains errors and needs correction or removal. "
        f"Reference: `{source_file}`\n"
    )

    # Don't duplicate markers
    if "PENDING REVISION" in doc_content:
        return True

    # Insert after frontmatter or at top
    if doc_content.lstrip().startswith("---"):
        second_delim = doc_content.find("---", doc_content.find("---") + 3)
        if second_delim != -1:
            insert_pos = doc_content.index("\n", second_delim) + 1
            doc_content = doc_content[:insert_pos] + revision_tag + doc_content[insert_pos:]
        else:
            doc_content = revision_tag + doc_content
    else:
        doc_content = revision_tag + doc_content

    doc_path.write_text(doc_content, encoding="utf-8")
    return True


if __name__ == "__main__":
    main()
