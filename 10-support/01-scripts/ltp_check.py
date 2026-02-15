#!/usr/bin/env python3
"""
LTP (Layer Thinking Protocol) 检查工具

功能：
1. check - 检查交付物是否完成LTP流程
2. report - 生成LTP检查报告

Usage:
    python ltp_check.py check --file <交付物文件>
    python ltp_check.py check --type problem --file <交付物>
    python ltp_check.py check --type task --file <交付物>
    python ltp_check.py check --type review --file <交付物>

Authority: RFC rfc--layer-thinking-protocol-20260215.md
"""

import os
import re
import sys
import argparse
from pathlib import Path
from datetime import datetime

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Configuration
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROOT_DIR = Path(__file__).resolve().parent.parent.parent  # SharedBrain/

# LTP Check Items
THINKING_CHECKLIST = [
    "已明确问题的真实层级",
    "已检查L-2到L4所有相关层级",
    "已评估对各层级的潜在影响",
    "已判断是否需要提级",
    "如需提级，已明确目标层级",
    "已准备提级提案（如需要）",
    "交付物符合目标层级的格式要求",
]

ACTION_CHECKLIST = [
    "行动方案已覆盖所有相关层级",
    "资源需求已评估（时间、人力、工具）",
    "风险已识别并有缓解措施",
    "里程碑和验收标准已明确",
    "相关方已通知/协调",
    "应急预案已准备",
]

PROBLEM_THINKING = [
    "问题根因已定位",
    "解决方案已覆盖所有相关方",
    "已评估副作用和风险",
    "已准备回滚方案",
]

PROBLEM_ACTION = [
    "修复步骤已文档化",
    "验证方法已确定",
    "回滚命令已测试",
]

TASK_THINKING = [
    "交付物已对齐目标层级",
    "已完成自测试/验证",
    "已更新相关文档",
    "已准备培训/交接（如需要）",
]

TASK_ACTION = [
    "交付物已部署到目标环境",
    "接收方已确认",
    "监控/告警已配置",
    "支持通道已建立",
]

REVIEW_THINKING = [
    "已验证提交者已完成LTP流程",
    "已逐层验证逻辑完备性",
    "已检查是否符合对应层级标准",
    "已准备审议结论",
]

REVIEW_ACTION = [
    "审议记录已归档",
    "决策通知已发送",
    "后续行动项已分配",
    "跟进机制已建立",
]

# ANSI colors
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_CYAN = "\033[96m"
C_RESET = "\033[0m"


def extract_ltp_status(content):
    """从内容中提取LTP状态"""
    status = {}

    # 检查 LTP-Status
    match = re.search(r'\*\*LTP-Status\*\*:\s*(\w+)', content)
    if match:
        status['ltp_status'] = match.group(1)

    # 检查 Layer-Diagnosis
    match = re.search(r'\*\*Layer-Diagnosis\*\*:\s*([\w-]+)', content)
    if match:
        status['layer'] = match.group(1)

    # 检查 Escalation-Required
    match = re.search(r'\*\*Escalation-Required\*\*:\s*(\w+)', content)
    if match:
        status['escalation'] = match.group(1)

    # 检查 Completeness-Check
    match = re.search(r'\*\*Completeness-Check\*\*:\s*(\w+)', content)
    if match:
        status['completeness'] = match.group(1)

    return status


def check_checklist(content, checklist, name):
    """检查清单项是否在内容中"""
    results = []
    for item in checklist:
        if item in content:
            results.append((item, True))
        else:
            results.append((item, False))
    return results


def cmd_check(args):
    """检查交付物是否完成LTP流程"""
    print(f"\n{C_CYAN}🔍 LTP 检查器{C_RESET}")
    print("=" * 60)

    # 读取文件
    filepath = Path(args.file)
    if not filepath.exists():
        print(f"{C_RED}❌ 文件不存在: {filepath}{C_RESET}")
        return 1

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 提取LTP状态
    status = extract_ltp_status(content)

    print(f"\n📄 文件: {filepath.name}")
    print(f"类型: {args.type}")

    # 检查LTP声明
    print(f"\n{C_BLUE}【LTP 声明检查】{C_RESET}")
    if status.get('ltp_status'):
        print(f"  LTP-Status: {status['ltp_status']}")
        print(f"  Layer-Diagnosis: {status.get('layer', 'N/A')}")
        print(f"  Escalation-Required: {status.get('escalation', 'N/A')}")
        print(f"  Completeness-Check: {status.get('completeness', 'N/A')}")
    else:
        print(f"  {C_YELLOW}⚠️  未找到LTP声明{C_RESET}")
        print(f"  {C_YELLOW}建议添加：{C_RESET}")
        print(f"    **LTP-Status**: COMPLETED")
        print(f"    **Layer-Diagnosis**: L2")
        print(f"    **Escalation-Required**: NO")
        print(f"    **Completeness-Check**: PASSED")

    # 根据类型选择检查清单
    if args.type == "problem":
        thinking_checklist = PROBLEM_THINKING
        action_checklist = PROBLEM_ACTION
    elif args.type == "task":
        thinking_checklist = TASK_THINKING
        action_checklist = TASK_ACTION
    elif args.type == "review":
        thinking_checklist = REVIEW_THINKING
        action_checklist = REVIEW_ACTION
    else:
        thinking_checklist = []
        action_checklist = []

    # 合并通用清单
    thinking_checklist = THINKING_CHECKLIST + thinking_checklist
    action_checklist = ACTION_CHECKLIST + action_checklist

    # 检查思考阶段清单
    print(f"\n{C_BLUE}【思考阶段检查】{C_RESET}")
    thinking_results = check_checklist(content, thinking_checklist, "思考")
    passed = sum(1 for _, r in thinking_results if r)
    total = len(thinking_results)
    for item, result in thinking_results:
        if result:
            print(f"  {C_GREEN}✅ {item}{C_RESET}")
        else:
            print(f"  {C_RED}❌ {item}{C_RESET}")
    print(f"  进度: {passed}/{total}")

    # 检查行动阶段清单
    print(f"\n{C_BLUE}【行动阶段检查】{C_RESET}")
    action_results = check_checklist(content, action_checklist, "行动")
    passed = sum(1 for _, r in action_results if r)
    total = len(action_results)
    for item, result in action_results:
        if result:
            print(f"  {C_GREEN}✅ {item}{C_RESET}")
        else:
            print(f"  {C_RED}❌ {item}{C_RESET}")
    print(f"  进度: {passed}/{total}")

    # 总结
    print("\n" + "=" * 60)
    total_passed = sum(1 for _, r in thinking_results + action_results if r)
    total_items = len(thinking_results) + len(action_results)
    percentage = (total_passed / total_items * 100) if total_items > 0 else 0

    if percentage >= 80:
        print(f"{C_GREEN}✅ LTP 检查通过 ({percentage:.0f}%){C_RESET}")
    elif percentage >= 50:
        print(f"{C_YELLOW}⚠️  LTP 检查部分通过 ({percentage:.0f}%){C_RESET}")
    else:
        print(f"{C_RED}❌ LTP 检查未通过 ({percentage:.0f}%){C_RESET}")

    print()
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="LTP (Layer Thinking Protocol) 检查工具"
    )
    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # check
    check_parser = subparsers.add_parser("check", help="检查交付物")
    check_parser.add_argument("--file", required=True, help="要检查的文件")
    check_parser.add_argument(
        "--type",
        choices=["problem", "task", "review"],
        default="task",
        help="交付物类型"
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    if args.command == "check":
        return cmd_check(args)

    return 0


if __name__ == "__main__":
    sys.exit(main())
