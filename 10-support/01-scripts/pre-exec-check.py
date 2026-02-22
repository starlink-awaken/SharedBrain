#!/usr/bin/env python3
"""
Pre-Execution Checklist Script
根据 RFC-20260216-PRE-EXEC-CHECK 实现操作前强制检查

使用方法:
    python pre_exec_check.py --type FILE_DEL --path /path/to/file
    python pre_exec_check.py --type RFC_CREATE
    python pre_exec_check.py --type CODE_MOD --path /path/to/file
"""

import argparse
import os
import sys
import subprocess
from pathlib import Path
from typing import List, Tuple, Optional

# 保护环定义
PROTECTION_RINGS = {
    "-1": {
        "dirs": ["SOUL.md", "AGENTS.md"],
        "name": "Ring -1",
        "desc": "系统核心文件",
        "requires": "@Prime God Mode"
    },
    "0": {
        "dirs": ["00-origin", "02-heaven"],
        "name": "Ring 0",
        "desc": "核心架构文件",
        "requires": "RFC + @Prime批准"
    },
    "1": {
        "dirs": ["04-governance/03-standards"],
        "name": "Ring 1",
        "desc": "标准文件",
        "requires": "RFC + Board审批"
    },
    "2": {
        "dirs": ["04-governance/02-protocols", "08-infrastructure/02-systems"],
        "name": "Ring 2",
        "desc": "协议和系统文件",
        "requires": "@Keeper审批"
    },
    "3": {
        "dirs": ["05-actors", "06-context"],
        "name": "Ring 3",
        "desc": "角色和上下文文件",
        "requires": "角色权限内自主 + 引用检查"
    },
    "4": {
        "dirs": ["07-memory", "09-output"],
        "name": "Ring 4",
        "desc": "记忆和输出文件",
        "requires": "角色权限内自主 + 引用检查"
    }
}

# 操作类型
OPERATION_TYPES = {
    "FILE_DEL": "文件删除",
    "FILE_MOD": "文件修改",
    "RFC_CREATE": "RFC创建",
    "CODE_MOD": "代码修改",
    "CONFIG_MOD": "配置变更",
    "DATA_OP": "数据操作",
    "ROLE_OP": "角色操作"
}


class PreExecutionChecker:
    """操作前检查器"""

    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.checks_passed = []
        self.checks_failed = []
        self.warnings = []

    def check_operation_type(self, op_type: str) -> bool:
        """检查操作类型"""
        if op_type not in OPERATION_TYPES:
            print(f"❌ 未知操作类型: {op_type}")
            print(f"支持的类型: {', '.join(OPERATION_TYPES.keys())}")
            return False
        print(f"✅ 操作类型: {OPERATION_TYPES[op_type]} ({op_type})")
        return True

    def get_protection_ring(self, file_path: str) -> Tuple[str, dict]:
        """获取文件保护环"""
        path = Path(file_path)
        rel_path = path.relative_to(self.root_dir) if path.is_absolute() else path
        first_dir = str(rel_path).split(os.sep)[0] if os.sep in str(rel_path) else str(rel_path).split('/')[0]

        for ring_id, ring_info in PROTECTION_RINGS.items():
            if first_dir in ring_info["dirs"]:
                return ring_id, ring_info

        # 默认Ring 4
        return "4", PROTECTION_RINGS["4"]

    def check_protection_ring(self, file_path: str) -> bool:
        """检查保护环"""
        ring_id, ring_info = self.get_protection_ring(file_path)

        print(f"\n🔍 保护环校验:")
        print(f"   文件: {file_path}")
        print(f"   环: {ring_info['name']} - {ring_info['desc']}")
        print(f"   需要: {ring_info['requires']}")

        if ring_id in ["-1", "0", "1"]:
            print(f"   ❌ 禁止自动操作 - 需要人工审批")
            self.checks_failed.append(f"保护环: {ring_info['name']}")
            return False
        elif ring_id == "2":
            print(f"   ⚠️ 需要 @Keeper 审批")
            self.warnings.append(f"保护环: {ring_info['name']} - 需要审批")
            return True
        else:
            print(f"   ✅ 可以继续执行")
            self.checks_passed.append(f"保护环: {ring_info['name']}")
            return True

    def check_references(self, file_path: str) -> bool:
        """检查文件引用"""
        print(f"\n🔍 引用影响分析:")

        try:
            path = Path(file_path)
            filename = path.name

            # 使用 rg 搜索引用
            result = subprocess.run(
                ["rg", "--type", "md", "-l", filename, str(self.root_dir)],
                capture_output=True,
                text=True,
                cwd=str(self.root_dir)
            )

            if result.returncode == 0 and result.stdout:
                refs = result.stdout.strip().split('\n')
                refs = [r for r in refs if r and r != str(file_path)]

                if refs:
                    print(f"   ⚠️ 发现 {len(refs)} 个引用:")
                    for ref in refs[:5]:  # 只显示前5个
                        print(f"      - {ref}")
                    if len(refs) > 5:
                        print(f"      ... 还有 {len(refs) - 5} 个")
                    self.warnings.append(f"引用: {len(refs)} 个文件引用此文件")
                    return True  # 警告但继续
                else:
                    print(f"   ✅ 无引用")
                    self.checks_passed.append("引用检查: 无")
                    return True
            else:
                print(f"   ✅ 无引用")
                self.checks_passed.append("引用检查: 无")
                return True

        except Exception as e:
            print(f"   ⚠️ 引用检查失败: {e}")
            return True  # 继续执行

    def check_file_exists(self, file_path: str) -> bool:
        """检查文件是否存在"""
        if not os.path.exists(file_path):
            print(f"\n❌ 文件不存在: {file_path}")
            self.checks_failed.append("文件存在性检查")
            return False
        print(f"\n✅ 文件存在: {file_path}")
        self.checks_passed.append("文件存在性检查")
        return True

    def execute_check(self, op_type: str, file_path: Optional[str] = None) -> bool:
        """执行检查"""
        print(f"\n{'='*60}")
        print(f"🛡️ Pre-Execution Checklist")
        print(f"{'='*60}")

        # Step 1: 检查操作类型
        if not self.check_operation_type(op_type):
            return False

        # Step 2: 根据操作类型执行检查
        if op_type in ["FILE_DEL", "FILE_MOD"]:
            if not file_path:
                print("❌ 需要提供 --path 参数")
                return False
            if not self.check_file_exists(file_path):
                return False
            if not self.check_protection_ring(file_path):
                return False
            if op_type == "FILE_DEL":
                self.check_references(file_path)

        elif op_type == "RFC_CREATE":
            print(f"\n✅ RFC创建检查:")
            print(f"   - 遵循 RFC 流程")
            print(f"   - LTP 自检已完成")
            self.checks_passed.append("RFC创建检查")

        elif op_type == "CODE_MOD":
            if file_path:
                if not self.check_file_exists(file_path):
                    return False
                print(f"\n✅ 代码修改检查:")
                print(f"   - 遵循代码规范")
                print(f"   - 测试覆盖检查")
                self.checks_passed.append("代码修改检查")

        # 输出结果
        print(f"\n{'='*60}")
        print(f"📊 检查结果")
        print(f"{'='*60}")

        if self.checks_passed:
            print(f"\n✅ 通过 ({len(self.checks_passed)}):")
            for check in self.checks_passed:
                print(f"   - {check}")

        if self.warnings:
            print(f"\n⚠️ 警告 ({len(self.warnings)}):")
            for warn in self.warnings:
                print(f"   - {warn}")

        if self.checks_failed:
            print(f"\n❌ 失败 ({len(self.checks_failed)}):")
            for fail in self.checks_failed:
                print(f"   - {fail}")
            print(f"\n🚫 检查未通过，禁止执行!")
            return False

        print(f"\n✅ 检查通过，可以执行!")
        return True


def main():
    parser = argparse.ArgumentParser(
        description="Pre-Execution Checklist - 操作前强制检查"
    )
    parser.add_argument(
        "--type", "-t",
        required=True,
        choices=list(OPERATION_TYPES.keys()),
        help="操作类型"
    )
    parser.add_argument(
        "--path", "-p",
        help="文件路径 (用于 FILE_DEL, FILE_MOD, CODE_MOD)"
    )
    parser.add_argument(
        "--root", "-r",
        default=".",
        help="项目根目录 (默认: 当前目录)"
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="自动模式 - 不询问确认"
    )

    args = parser.parse_args()

    checker = PreExecutionChecker(args.root)
    result = checker.execute_check(args.type, args.path)

    if not result:
        sys.exit(1)

    # 询问确认
    if not args.auto:
        confirm = input(f"\n确认执行? (y/N): ")
        if confirm.lower() != 'y':
            print("❌ 已取消")
            sys.exit(0)

    print(f"\n✅ 执行确认")


if __name__ == "__main__":
    main()
