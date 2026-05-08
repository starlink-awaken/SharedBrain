from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from pathlib import Path

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for cli.py'
Tags:
- auto-metadata
Authority: organs/D-Logos/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cli ≡ CLI
# 内涵 ≝ {Cli}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, Cli)}
# 功能 ⊢ {Init_Cli, Execute_Cli, Validate_Cli}
# =============================================================================


"""文档对齐 CLI 工具 - D-Logos (逻各斯域)

Usage:
    python -m organs.D_Logos.organs.cli scan          # 扫描文档和代码
    python -m organs.D_Logos.organs.cli diff          # 生成差异报告
    python -m organs.D_Logos.organs.cli report        # 生成人类可读报告
    python -m organs.D_Logos.organs.cli fix           # 自动修复
    python -m organs.D_Logos.organs.cli verify        # CI 验证模式
    python -m organs.D_Logos.organs.cli align         # 增强版对齐（使用 AlignmentEngine）
    python -m organs.D_Logos.organs.cli req           # 需求管理
    python -m organs.D_Logos.organs.cli meta-validate # 元验证（验证验证工具）
    python -m organs.D_Logos.organs.cli meta-evolve   # 元演化（智能文档更新）
"""

_log = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="文档 - 实现对齐工具 (D-Logos)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python -m organs.D_Logos.organs.cli scan --docs docs --code organs
    python -m organs.D_Logos.organs.cli diff --output diff-report.json
    python -m organs.D_Logos.organs.cli report --input diff-report.json --format markdown
    python -m organs.D_Logos.organs.cli verify --threshold 90 --fail-on type_b
    python -m organs.D_Logos.organs.cli align --enhanced
    python -m organs.D_Logos.organs.cli req create --title "新功能"
    python -m organs.D_Logos.organs.cli meta-validate --benchmark tiny
    python -m organs.D_Logos.organs.cli meta-evolve --before old.py --after new.py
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
        choices=["any", "type_b", "type_d", "critical"],
        default="type_b",
        help="失败条件 (默认：type_b)",
    )
    verify_parser.add_argument("--input", type=str, help="差异报告 JSON 文件 (如不提供则重新扫描)")
    verify_parser.add_argument(
        "--output", type=str, default="verify-result.json", help="验证结果输出"
    )

    # align 命令 (增强版)
    align_parser = subparsers.add_parser("align", help="增强版对齐验证")
    align_parser.add_argument("--docs", type=str, default="docs", help="文档目录 (默认：docs)")
    align_parser.add_argument("--code", type=str, default=".", help="代码目录 (默认：.)")
    align_parser.add_argument(
        "--output",
        type=str,
        default="enhanced-report.md",
        help="输出报告 (默认：enhanced-report.md)",
    )
    align_parser.add_argument(
        "--format",
        choices=["markdown", "html", "json"],
        default="markdown",
        help="输出格式 (默认：markdown)",
    )
    align_parser.add_argument("--enhanced", action="store_true", help="使用增强版对齐引擎")

    # req 命令 (需求管理)
    req_parser = subparsers.add_parser("req", help="需求管理")
    req_subparsers = req_parser.add_subparsers(dest="req_command", help="需求管理命令")

    # req create
    req_create_parser = req_subparsers.add_parser("create", help="创建需求")
    req_create_parser.add_argument("--title", type=str, required=True, help="需求标题")
    req_create_parser.add_argument(
        "--type",
        type=str,
        choices=["functional", "non_functional", "technical", "business"],
        default="functional",
        help="需求类型",
    )
    req_create_parser.add_argument("--desc", type=str, default="", help="需求描述")
    req_create_parser.add_argument(
        "--priority", type=str, choices=["P0", "P1", "P2"], default="P2", help="优先级"
    )
    req_create_parser.add_argument("--author", type=str, help="作者")

    # req list
    req_list_parser = req_subparsers.add_parser("list", help="列出需求")
    req_list_parser.add_argument("--status", type=str, help="按状态过滤")
    req_list_parser.add_argument("--type", type=str, help="按类型过滤")

    # req link
    req_link_parser = req_subparsers.add_parser("link", help="关联需求到代码")
    req_link_parser.add_argument("--req", type=str, required=True, help="需求 ID")
    req_link_parser.add_argument("--code", type=str, required=True, help="代码实体")

    # req export
    req_export_parser = req_subparsers.add_parser("export", help="导出需求")
    req_export_parser.add_argument(
        "--output", type=str, default="requirements.json", help="输出文件"
    )

    # meta-validate 命令
    meta_validate_parser = subparsers.add_parser("meta-validate", help="元验证 - 验证验证工具")
    meta_validate_parser.add_argument(
        "--benchmark",
        type=str,
        choices=["tiny", "small", "medium"],
        default="tiny",
        help="基准测试套件 (默认: tiny)",
    )
    meta_validate_parser.add_argument(
        "--ground-truth", type=str, default=None, help="基准真值JSON文件路径"
    )
    meta_validate_parser.add_argument(
        "--output", type=str, default="meta-validate-report.json", help="输出文件"
    )

    # meta-evolve 命令
    meta_evolve_parser = subparsers.add_parser("meta-evolve", help="元演化 - 智能文档更新")
    meta_evolve_parser.add_argument("--before", type=str, required=True, help="变更前代码文件")
    meta_evolve_parser.add_argument("--after", type=str, required=True, help="变更后代码文件")
    meta_evolve_parser.add_argument("--doc", type=str, help="相关文档文件")
    meta_evolve_parser.add_argument(
        "--output", type=str, default="meta-evolve-suggestions.json", help="输出文件"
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
    elif args.command == "align":
        run_align(args)
    elif args.command == "req":
        run_req(args)
    elif args.command == "meta-validate":
        run_meta_validate(args)
    elif args.command == "meta-evolve":
        run_meta_evolve(args)
    else:
        parser.print_help()
        sys.exit(1)


def run_scan(args: argparse.Namespace) -> None:
    """运行扫描"""
    from doc_extractor import DocStatementExtractor
    from impl_scanner import ImplementationScanner

    docs_dir = Path(args.docs)
    code_dir = Path(args.code)
    output_dir = Path(args.output)

    output_dir.mkdir(parents=True, exist_ok=True)

    if not args.skip_docs:
        _log.info("\n📄 扫描文档目录：{docs_dir}")
        doc_extractor = DocStatementExtractor()
        doc_extractor.extract_from_directory(docs_dir)
        doc_extractor.export_ast(output_dir / "doc-ast.json")
        _log.info("  文档 AST: {output_dir / 'doc-ast.json'}")
    else:
        _log.info("\n⏭️  跳过文档扫描")

    if not args.skip_code:
        _log.info("\n🔍 扫描代码目录：{code_dir}")
        impl_scanner = ImplementationScanner(code_dir)
        impl_scanner.scan()
        impl_scanner.export_manifest(output_dir / "impl-manifest.json")
        _log.info("  实现清单：{output_dir / 'impl-manifest.json'}")
    else:
        _log.info("\n⏭️  跳过代码扫描")

    _log.info("\n✅ 扫描完成")


def run_diff(args: argparse.Namespace) -> None:
    """运行差异分析"""
    from diff_analyzer import DiffAnalyzer

    doc_ast = Path(args.doc_ast) if args.doc_ast else Path("output/doc-ast.json")
    impl_manifest = (
        Path(args.impl_manifest) if args.impl_manifest else Path("output/impl-manifest.json")
    )
    output = Path(args.output)

    if not doc_ast.exists():
        _log.info("错误：文档 AST 文件不存在：{doc_ast}")
        _log.info("请先运行：python -m docs.tools.cli scan")
        sys.exit(1)

    if not impl_manifest.exists():
        _log.info("错误：实现清单文件不存在：{impl_manifest}")
        _log.info("请先运行：python -m docs.tools.cli scan")
        sys.exit(1)

    analyzer = DiffAnalyzer()
    report = analyzer.analyze(doc_ast, impl_manifest)
    analyzer.export_report(report, output)

    report.matched_count / max(1, report.total_declarations) * 100

    _log.info("\n✅ 差异分析完成:")
    _log.info("  对齐率：{alignment_rate:.1f}%")
    _log.info(
        f"  差异分布：A={report.diff_type_a}, B={report.diff_type_b}, "
        f"C={report.diff_type_c}, D={report.diff_type_d}"
    )
    _log.info("  报告：{output}")


def run_report(args: argparse.Namespace) -> None:
    """生成人类可读报告"""
    input_path = Path(args.input)
    output = Path(args.output)

    if not input_path.exists():
        _log.info("错误：输入文件不存在：{input_path}")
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

    _log.info("✅ 报告已生成：{output}")


def run_fix(args: argparse.Namespace) -> None:
    """自动修复"""
    input_path = Path(args.input)

    if not input_path.exists():
        _log.info("错误：输入文件不存在：{input_path}")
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
        _log.info("无需修复的项目")
        return

    _log.info("发现 {len(to_fix)} 个需要修复的项目:")
    for _rec in to_fix:
        _log.info("  - {rec['declaration_name']}: {rec['action']} ({rec['diff_type']})")

    if not auto_confirm and not dry_run:
        confirm = input("\n确认执行修复？[y/N]: ")
        if confirm.lower() != "y":
            _log.info("已取消")
            return

    # 执行修复
    fixed_count = 0
    for rec in to_fix:
        if dry_run:
            _log.info("  [DRY RUN] 修复 {rec['declaration_name']}")
        else:
            success = apply_fix(rec)
            if success:
                fixed_count += 1
                _log.info("  ✅ 修复 {rec['declaration_name']}")
            else:
                _log.info("  ❌ 修复失败 {rec['declaration_name']}")

    _log.info("\n修复完成：{fixed_count}/{len(to_fix)}")


def run_verify(args: argparse.Namespace) -> None:
    """CI 验证模式"""
    from diff_analyzer import DiffAnalyzer
    from doc_extractor import DocStatementExtractor
    from impl_scanner import ImplementationScanner

    # 如果提供了输入文件，直接使用
    if args.input and Path(args.input).exists():
        with open(args.input, encoding="utf-8") as f:
            data = json.load(f)
        summary = data["summary"]
    else:
        # 否则重新扫描和分析
        _log.info("🔍 运行扫描...")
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
        _log.info("❌ 验证失败：对齐率 {summary['alignment_rate']}% < 阈值 {threshold}%")
        sys.exit(1)

    # 检查失败条件
    fail_on = args.fail_on
    if fail_on == "any" and summary["total_diffs"] > 0:
        _log.info("❌ 验证失败：发现 {summary['total_diffs']} 个差异")
        sys.exit(1)
    elif fail_on == "type_b" and summary["diff_type_b"] > 0:
        _log.info("❌ 验证失败：发现 {summary['diff_type_b']} 个 Type B 差异 (实现缺失)")
        sys.exit(1)
    elif fail_on == "type_d" and summary["diff_type_d"] > 0:
        _log.info("❌ 验证失败：发现 {summary['diff_type_d']} 个 Type D 差异 (实现偏差)")
        sys.exit(1)

    _log.info("✅ 验证通过：对齐率 {summary['alignment_rate']}%")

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
    """修复 Type A 差异 (更新文档)"""
    source_file = Path(rec["source"])
    if not source_file.exists():
        _log.info("  ⚠️  源文件不存在: {source_file}")
        return False

    try:
        # 读取文档内容
        content = source_file.read_text(encoding="utf-8")

        # 获取声明名称和位置
        declaration_name = rec.get("declaration_name", "")
        line_num = rec.get("line", 1)
        action = rec.get("action", "update")

        _log.info("  📄 定位文档: {source_file}:{line_num}")
        _log.info("     声明: {declaration_name}")
        _log.info("     操作: {action}")

        # 查找声明位置
        lines = content.split("\n")
        if line_num > 0 and line_num <= len(lines):
            lines[line_num - 1]
            _log.info("     当前内容: {target_line.strip()[:80]}")

        # 生成更新建议（实际更新需要更复杂的逻辑）
        suggestion = rec.get("description", "")
        if suggestion:
            _log.info("     建议: {suggestion}")

        # 记录修复历史
        history_file = source_file.parent / ".fix-history.json"
        history = []
        if history_file.exists():
            try:
                history = json.loads(history_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, ValueError):
                pass

        history.append(
            {
                "timestamp": time.time(),
                "type": "type_a",
                "declaration": declaration_name,
                "source": str(source_file),
                "line": line_num,
                "action": action,
                "status": "suggested",
            }
        )

        history_file.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")
        _log.info("  💾 已记录修复建议到: {history_file}")

        # 返回 True 表示处理完成（注意：这只是建议记录，实际文档更新需要人工或更复杂的自动化）
        return True

    except (TypeError, ValueError, AttributeError, RuntimeError, OSError):
        _log.info("  ❌ 修复失败: {e}")
        return False


def fix_type_c(rec: dict) -> bool:
    """修复 Type C 差异 (修正文档)"""
    source_file = Path(rec["source"])
    if not source_file.exists():
        _log.info("  ⚠️  源文件不存在: {source_file}")
        return False

    try:
        # 读取文档内容
        content = source_file.read_text(encoding="utf-8")

        # 获取声明信息
        declaration_name = rec.get("declaration_name", "")
        line_num = rec.get("line", 1)
        description = rec.get("description", "")

        _log.info("  📄 定位文档: {source_file}:{line_num}")
        _log.info("     声明: {declaration_name}")
        _log.info("     问题: {description}")

        # 标记文档为待修正
        lines = content.split("\n")
        if line_num > 0 and line_num <= len(lines):
            target_line = lines[line_num - 1]

            # 添加 TODO 标记（如果还没有）
            if "TODO" not in target_line and "FIXME" not in target_line:
                marker = f"  <!-- FIXME: {description} -->"
                lines.insert(line_num, marker)
                _log.info("  ✏️  已添加修正标记")

                # 写回文件
                new_content = "\n".join(lines)
                source_file.write_text(new_content, encoding="utf-8")
            else:
                _log.info("  ℹ️  文档已有标记")

        # 记录修正历史
        corrections_file = source_file.parent / ".corrections.json"
        corrections = []
        if corrections_file.exists():
            try:
                corrections = json.loads(corrections_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, ValueError):
                pass

        corrections.append(
            {
                "timestamp": time.time(),
                "type": "type_c",
                "declaration": declaration_name,
                "source": str(source_file),
                "line": line_num,
                "description": description,
                "status": "marked",
            }
        )

        corrections_file.write_text(
            json.dumps(corrections, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        _log.info("  💾 已记录修正历史到: {corrections_file}")

        return True

    except (TypeError, ValueError, AttributeError, RuntimeError, OSError):
        _log.info("  ❌ 修正失败: {e}")
        return False


def run_align(args: argparse.Namespace) -> None:
    """运行增强版对齐验证"""
    from alignment_engine import AlignmentEngine

    _log.info("\n🔍 运行增强版对齐验证...")

    engine = AlignmentEngine(Path("."))

    # 扫描
    scan_result = engine.scan(
        docs_dir=Path(args.docs),
        code_dir=Path(args.code),
    )

    _log.info("  文档数: {scan_result.doc_count}")
    _log.info("  代码实体数: {scan_result.code_entity_count}")
    _log.info("  扫描时间: {scan_result.scan_time:.2f}s")

    # 分析
    report = engine.analyze(
        doc_ast_path=scan_result.doc_ast_path,
        impl_manifest_path=scan_result.impl_manifest_path,
    )

    _log.info("\n✅ 分析完成:")
    _log.info("  对齐率: {report.alignment_rate:.1f}%")
    _log.info("  问题数: {len(report.issues)}")
    _log.info("  严重问题: {report.by_severity.get('critical', 0)}")
    _log.info("  高优先级: {report.by_severity.get('high', 0)}")

    # 生成报告
    engine.generate_report(
        output_path=Path(args.output),
        format=args.format,
        enhanced_report=report,
    )

    _log.info("\n✅ 增强报告已生成: {args.output}")


def run_req(args: argparse.Namespace) -> None:
    """需求管理"""
    from req_manager import (
        RequirementManager,
        RequirementType,
    )

    manager = RequirementManager(Path("."))
    manager.load_requirements()

    if args.req_command == "create":
        type_map = {
            "functional": RequirementType.FUNCTIONAL,
            "non_functional": RequirementType.NON_FUNCTIONAL,
            "technical": RequirementType.TECHNICAL,
            "business": RequirementType.BUSINESS,
        }
        req = manager.create_requirement(
            title=args.title,
            req_type=type_map[args.type],
            description=args.desc,
            author=args.author,
            priority=args.priority,
        )
        manager.save_requirements()
        _log.info("✅ 需求已创建: {req.id} - {req.title}")

    elif args.req_command == "list":
        _log.info("\n📋 需求列表:")
        for _req_id, req in manager.requirements.items():
            f"[{req.status.value.upper()}]"
            _log.info("  {status_str} {req.id}: {req.title} ({req.type.value})")
        _log.info("\n总计: {len(manager.requirements)} 个需求")

    elif args.req_command == "link":
        success = manager.link_to_code(args.req, args.code)
        manager.save_requirements()
        if success:
            _log.info("✅ 需求 {args.req} 已关联到代码: {args.code}")

    elif args.req_command == "export":
        manager.export_json(Path(args.output))

    else:
        _log.info("请指定需求管理命令: create, list, link, export")


def run_meta_validate(args: argparse.Namespace) -> None:
    """运行元验证"""
    from meta_validate import MetaValidateEngine

    _log.info("\n🔍 运行元验证...")

    engine = MetaValidateEngine(Path("."))

    # 如果提供了基准真值文件，先加载
    ground_truth_result = None
    if args.ground_truth:
        gt_path = Path(args.ground_truth)
        if gt_path.exists():
            engine.load_ground_truth_from_file(gt_path)
            _log.info("  已加载 {count} 个基准真值注解")

            # 运行基准真值验证
            ground_truth_result = engine.validate_against_ground_truth()

    # 运行基准测试
    benchmark = engine.run_benchmark(args.benchmark)

    # 保存结果
    output = Path(args.output)
    result = {
        "benchmark": {
            "suite": benchmark.suite_name,
            "total_tests": benchmark.total_tests,
            "passed_tests": benchmark.passed_tests,
            "failed_tests": benchmark.failed_tests,
            "pass_rate": benchmark.pass_rate,
            "duration": benchmark.duration,
        },
        "ground_truth": ground_truth_result,
        "timestamp": time.time(),
    }

    with open(output, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    _log.info("\n✅ 元验证完成:")
    _log.info("  基准测试: {args.benchmark}")
    _log.info("  通过率: {benchmark.pass_rate:.1%}")

    if ground_truth_result:
        _log.info("  基准真值验证:")
        _log.info("    - 总数: {ground_truth_result['total']}")
        _log.info("    - 通过: {ground_truth_result['passed']}")
        _log.info("    - 准确率: {ground_truth_result['accuracy']:.1%}")

    _log.info("  报告: {output}")


def run_meta_evolve(args: argparse.Namespace) -> None:
    """运行元演化"""
    from meta_evolve import (
        MetaEvolveEngine,
    )

    _log.info("\n🔄 运行元演化...")

    # 读取代码文件
    before_path = Path(args.before)
    after_path = Path(args.after)

    if not before_path.exists():
        _log.info("错误: 文件不存在: {before_path}")
        sys.exit(1)
    if not after_path.exists():
        _log.info("错误: 文件不存在: {after_path}")
        sys.exit(1)

    before_code = before_path.read_text(encoding="utf-8")
    after_code = after_path.read_text(encoding="utf-8")

    engine = MetaEvolveEngine(Path("."))

    # 分析变更
    semantics = engine.analyze_code_changes(
        before_code=before_code,
        after_code=after_code,
        file_path=after_path.name,
    )

    # 读取当前文档（如果有）
    current_doc = ""
    if args.doc and Path(args.doc).exists():
        current_doc = Path(args.doc).read_text(encoding="utf-8")

    # 生成更新建议
    suggestions = engine.generate_update_suggestions(semantics, current_doc)

    # 预测影响
    impact = engine.predict_impact(semantics)

    # 保存结果
    output = Path(args.output)
    result = {
        "change_semantics": {
            "change_type": semantics.change_type.value,
            "impact_level": semantics.impact_level.value,
            "confidence": semantics.confidence,
            "breaking": semantics.breaking,
            "description": semantics.description,
            "affected_entities": semantics.affected_entities,
        },
        "suggestions": [
            {
                "id": s.id,
                "type": s.type.value,
                "description": s.description,
                "confidence": s.confidence,
                "suggestion": s.suggestion,
            }
            for s in suggestions
        ],
        "impact_prediction": {
            "affected_docs": impact.affected_docs,
            "affected_sections": impact.affected_sections,
            "estimated_effort": impact.estimated_effort,
            "priority": impact.priority,
        },
        "timestamp": time.time(),
    }

    with open(output, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    _log.info("\n✅ 元演化完成:")
    _log.info("  变更类型: {semantics.change_type.value}")
    _log.info("  影响级别: {semantics.impact_level.value}")
    _log.info("  置信度: {semantics.confidence:.2f}")
    _log.info("  建议数: {len(suggestions)}")
    _log.info("  预计工作量: {impact.estimated_effort}")
    _log.info("  优先级: {impact.priority}")
    _log.info("  输出: {output}")


if __name__ == "__main__":
    import time

    main()
