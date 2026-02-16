#!/usr/bin/env python3
"""
LPP (Layer Promotion Protocol) - 层级归纳协议实施工具

功能：
1. scan - 扫描可归纳的资产
2. extract - 从Memory提取洞见 (M-Extract)
3. promote - 晋升资产到更高层级
4. track - 追踪归纳路径

Usage:
    python lpp.py scan [--type M-Extract|P-Promote|S-Promote|L-Promote]
    python lpp.py extract --source <file> --target <type>
    python lpp.py promote --from <file> --to <target_layer>
    python lpp.py track [--file <file>]

Authority: RFC rfc--layer-promotion-protocol-20260215.md
"""

import os
import re
import sys
import json
import argparse
from pathlib import Path
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, DefaultDict, Any, Optional

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Configuration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROOT_DIR = Path(__file__).resolve().parent.parent.parent  # SharedBrain/
MEMORY_DIR = ROOT_DIR / "07-memory"
FEEDBACK_DIR = MEMORY_DIR / "01-feedback"
KNOWLEDGE_DIR = MEMORY_DIR / "02-knowledge"
ARCHIVE_DIR = ROOT_DIR / "09-output" / "02-archive" / "Promoted"

# LPP Type definitions
LPP_TYPES: Dict[str, Dict[str, Any]] = {
    "M-Extract": {
        "source_layer": "L4",
        "target_layer": "L3",
        "min_count": 5,
        "category": "feedback",
    },
    "P-Promote": {
        "source_layer": "L3",
        "target_layer": "L2",
        "min_count": 3,
        "category": "pattern",
    },
    "S-Promote": {
        "source_layer": "L2",
        "target_layer": "L1",
        "min_count": 2,
        "category": "standard",
    },
}

# ANSI colors
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_CYAN = "\033[96m"
C_RESET = "\033[0m"


def scan_feedback_for_pattern() -> DefaultDict[str, List[str]]:
    """扫描Feedback目录，找出可归纳的模式
    
    Returns:
        Dictionary mapping pattern names to lists of file paths
    """
    patterns: DefaultDict[str, List[str]] = defaultdict(list)

    if not FEEDBACK_DIR.exists():
        print(f"{C_YELLOW}⚠️  Feedback目录不存在: {FEEDBACK_DIR}{C_RESET}")
        return patterns

    # 按文件名模式分组
    for f in FEEDBACK_DIR.glob("*.md"):
        # 提取模式前缀 (如 "0-a-4", "delivery--kiro", "rfc-"等)
        name = f.stem
        # 去除日期后缀
        match = re.match(r'^([a-z0-9-]+)--', name)
        if match:
            pattern = match.group(1)
            patterns[pattern].append(str(f.relative_to(ROOT_DIR)))

    return patterns


def check_trigger_conditions(lpp_type: str, pattern_files: List[str]) -> Dict[str, Any]:
    """检查是否满足触发条件
    
    Args:
        lpp_type: LPP type name
        pattern_files: List of file paths
        
    Returns:
        Dictionary with trigger status and details
    """
    config = LPP_TYPES.get(lpp_type)
    if not config:
        return {"triggered": False, "reason": f"未知类型: {lpp_type}"}

    min_count = config["min_count"]
    file_count = len(pattern_files)

    if file_count >= min_count:
        return {
            "triggered": True,
            "count": file_count,
            "required": min_count,
            "files": pattern_files,
        }
    else:
        return {
            "triggered": False,
            "count": file_count,
            "required": min_count,
            "files": pattern_files,
        }


def cmd_scan(args):
    """扫描可归纳的资产"""
    print(f"\n{C_CYAN}🔍 LPP 扫描器{C_RESET}")
    print("=" * 50)

    patterns = scan_feedback_for_pattern()

    print(f"\n发现 {len(patterns)} 个文件模式:\n")

    for lpp_type, config in LPP_TYPES.items():
        print(f"\n{C_BLUE}【{lpp_type}】{C_RESET} (需要 ≥ {config['min_count']} 条)")

        # 检查每个模式是否满足条件
        for pattern, files in patterns.items():
            result = check_trigger_conditions(lpp_type, files)

            if args.type and args.type != lpp_type:
                continue

            if result["triggered"]:
                print(f"  {C_GREEN}✅ {pattern}: {result['count']} 条 → 可触发{C_RESET}")
                for f in files[:3]:
                    print(f"      - {f}")
                if len(files) > 3:
                    print(f"      ... 共 {len(files)} 个")
            else:
                if args.verbose or result["count"] > 0:
                    print(f"  {C_YELLOW}⏸️  {pattern}: {result['count']} 条{C_RESET}")

    print()


def cmd_extract(args):
    """从源文件提取洞见，生成归纳文档"""
    print(f"\n{C_CYAN}📦 M-Extract 提取器{C_RESET}")
    print("=" * 50)

    source_file = Path(args.source)
    if not source_file.exists():
        print(f"{C_RED}❌ 源文件不存在: {source_file}{C_RESET}")
        return 1

    # 读取源文件
    with open(source_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # 提取标题
    title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    title = title_match.group(1) if title_match else source_file.stem

    # 提取元数据
    metadata = {}
    lines = content.split('\n')[:20]
    for line in lines:
        match = re.match(r'\*\*([^*]+)\*\*:\s*(.+)', line)
        if match:
            metadata[match.group(1).strip()] = match.group(2).strip()

    # 提取关键内容（去除元数据和标题后的第一段）
    body = re.sub(r'^#\s+.+\n', '', content, flags=re.MULTILINE)
    body = re.sub(r'^---[\s\S]*?---\n', '', body)
    body = body.strip()[:500]  # 取前500字符

    # 生成提取报告
    extract_report = f"""# 📦 提取报告: {title}

**Status**: DRAFT
**Version**: 0.1
**Created**: {datetime.now().strftime('%Y-%m-%d')}
**Extracted-From**: {source_file.relative_to(ROOT_DIR)}
**Extraction-Type**: M-Extract

---

## 源文件

- {source_file.relative_to(ROOT_DIR)}

## 元数据

| 键 | 值 |
|:---|:---|
{chr(10).join(f"| {k} | {v} |" for k, v in metadata.items())}

## 内容摘要

{body}

## 待处理

- [ ] 脱敏处理
- [ ] 形式化验证
- [ ] 评审提交
"""

    output_file = ROOT_DIR / "07-memory" / "02-knowledge" / f"extract--{source_file.stem}.md"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(extract_report)

    print(f"{C_GREEN}✅ 提取报告已生成: {output_file.relative_to(ROOT_DIR)}{C_RESET}")
    return 0


def cmd_track(args):
    """追踪归纳路径"""
    print(f"\n{C_CYAN}🔗 LPP 路径追踪器{C_RESET}")
    print("=" * 50)

    # 查找所有已归纳的资产
    promoted_files = []

    # 在09-output/02-archive/Promoted目录查找
    if ARCHIVE_DIR.exists():
        for f in ARCHIVE_DIR.rglob("*.md"):
            content = f.read_text(encoding='utf-8')
            if "Promoted-From:" in content or "Promotion-Type:" in content:
                promoted_files.append(f)

    if not promoted_files:
        print(f"\n{C_YELLOW}⚠️  暂无已归纳的资产{C_RESET}")
        return 0

    print(f"\n发现 {len(promoted_files)} 个已归纳资产:\n")

    for f in promoted_files:
        rel_path = f.relative_to(ROOT_DIR)
        content = f.read_text(encoding='utf-8')

        # 提取归纳信息
        promoted_from = re.search(r'\*\*Promoted-From\*\*:\s*(.+)', content)
        promotion_type = re.search(r'\*\*Promotion-Type\*\*:\s*(.+)', content)

        print(f"📄 {rel_path}")
        if promotion_type:
            print(f"   类型: {promotion_type.group(1)}")
        if promoted_from:
            print(f"   源: {promoted_from.group(1)}")
        print()

    return 0


def main():
    parser = argparse.ArgumentParser(
        description="LPP (Layer Promotion Protocol) - 层级归纳协议工具"
    )
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # scan
    scan_parser = subparsers.add_parser("scan", help="扫描可归纳的资产")
    scan_parser.add_argument("--type", choices=["M-Extract", "P-Promote", "S-Promote"], help="筛选类型")
    scan_parser.add_argument("-v", "--verbose", action="store_true", help="显示详细信息")

    # extract
    extract_parser = subparsers.add_parser("extract", help="提取洞见 (M-Extract)")
    extract_parser.add_argument("--source", required=True, help="源文件路径")
    extract_parser.add_argument("--target", help="目标类型")

    # track
    track_parser = subparsers.add_parser("track", help="追踪归纳路径")
    track_parser.add_argument("--file", help="特定文件")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    if args.command == "scan":
        return cmd_scan(args)
    elif args.command == "extract":
        return cmd_extract(args)
    elif args.command == "track":
        return cmd_track(args)

    return 0


if __name__ == "__main__":
    sys.exit(main())
