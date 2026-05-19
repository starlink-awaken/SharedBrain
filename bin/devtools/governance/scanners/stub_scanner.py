from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Stub Scanner ≡ Scanner
# 内涵 ≝ {Stub, Scanner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, StubScanner)}
# 功能 ⊢ {Stub_Scanner, Init_Stub, Validate_Scanner}
# =============================================================================

"""
扫描所有 NotImplementedError 并生成报告。

用法:
    python bin/devtools/governance/scanners/stub_scanner.py [--fail-count N]

选项:
    --fail-count N  如果 stub 数量超过 N，返回非零退出码（默认: 0，即不失败）
    --json          输出 JSON 格式
"""


import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

_STUB_SCANNER_FILE_READ_ERRORS = (
    OSError,
    UnicodeError,
)
_STUB_SCANNER_SUPPORTED_ERROR_MODULE_PREFIXES = ("builtins",)


def _is_supported_stub_scanner_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _STUB_SCANNER_SUPPORTED_ERROR_MODULE_PREFIXES
    )


def scan_file(filepath: Path) -> list[dict]:
    """扫描单个文件中的 NotImplementedError"""
    results = []

    try:
        content = filepath.read_text(encoding="utf-8")
    except _STUB_SCANNER_FILE_READ_ERRORS as exc:
        if not _is_supported_stub_scanner_error(exc):
            raise
        return results

    lines = content.split("\n")

    for i, line in enumerate(lines, 1):
        if "raise NotImplementedError" in line:
            # 提取错误消息
            match = re.search(r'raise NotImplementedError\(["\']?(.+?)["\']?\)', line)
            message = match.group(1) if match else "未提供描述"

            # 获取上下文（前几行）
            context_start = max(0, i - 5)
            context = "\n".join(lines[context_start:i])

            results.append(
                {
                    "file": str(filepath.relative_to(Path.cwd())),
                    "line": i,
                    "message": message,
                    "context": context,
                }
            )

    return results


def scan_directory(root: Path, exclude_patterns: list[str]) -> dict:
    """扫描目录中的所有 Python 文件"""
    all_results = []
    stats = defaultdict(int)

    for py_file in root.rglob("*.py"):
        # 排除测试文件和虚拟环境
        rel_path = str(py_file.relative_to(root))

        if any(pattern in rel_path for pattern in exclude_patterns):
            continue

        results = scan_file(py_file)

        if results:
            all_results.extend(results)
            stats[str(py_file.parent.relative_to(root))] += len(results)

    return {
        "total": len(all_results),
        "by_directory": dict(stats),
        "details": all_results,
    }


def main():
    parser = argparse.ArgumentParser(description="扫描 NotImplementedError stub")
    parser.add_argument("--fail-count", type=int, default=0, help="超过此数量时失败")
    parser.add_argument("--json", action="store_true", help="输出 JSON 格式")
    parser.add_argument("--root", type=str, default=".", help="扫描根目录")
    args = parser.parse_args()

    root = Path(args.root).resolve()

    exclude_patterns = [
        "test_",
        "/tests/",
        "/.venv/",
        "/venv/",
        "/__pycache__/",
        "/site-packages/",
        "conftest.py",
    ]

    report = scan_directory(root, exclude_patterns)

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print("=" * 60)
        print("NotImplementedError Stub 扫描报告")
        print("=" * 60)
        print(f"\n总计: {report['total']} 处\n")

        if report["by_directory"]:
            print("按目录分布:")
            for dir_path, count in sorted(
                report["by_directory"].items(), key=lambda x: x[1], reverse=True
            )[:10]:
                print(f"  {dir_path}: {count} 处")

        print("\n详细列表 (前 20 处):")
        for item in report["details"][:20]:
            print(f"\n  📁 {item['file']}:{item['line']}")
            print(f"     消息: {item['message'][:60]}...")

    if args.fail_count > 0 and report["total"] > args.fail_count:
        print(f"\n❌ 失败: 发现 {report['total']} 处 stub，超过阈值 {args.fail_count}")
        sys.exit(1)

    return 0


if __name__ == "__main__":
    sys.exit(main())
