#!/usr/bin/env python3
"""
Pre-commit Hook - 轻量级审计系统

功能:
- 断链检查
- 命名规范检查

使用:
    将此脚本复制到 .git/hooks/pre-commit
    或使用 install-hooks.py 安装
"""

import subprocess
import sys
import os
from pathlib import Path

# 配置
ROOT_DIR = Path(__file__).parent.parent.absolute()
IGNORE_PATTERNS = [
    "node_modules",
    ".venv",
    ".git",
    "99-backup",
    "__pycache__",
]


def run_command(cmd, cwd=None):
    """运行命令并返回结果"""
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd or ROOT_DIR,
            capture_output=True,
            text=True,
            timeout=60
        )
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return -1, "", str(e)


def check_naming_violations():
    """检查命名违规"""
    print("🔍 检查命名规范...")

    # 运行 synapse health 获取命名违规
    code, stdout, stderr = run_command(
        ["python3", "10-support/01-scripts/synapse.py", "health"]
    )

    if "命名违规" in stdout:
        # 提取违规数量
        for line in stdout.split("\n"):
            if "命名违规" in line:
                print(f"   {line.strip()}")
                # 命名违规不阻止提交，仅警告
                return 0

    print("   ✅ 命名检查通过")
    return 0


def check_broken_links():
    """检查断链"""
    print("🔗 检查断链...")

    code, stdout, stderr = run_command(
        ["python3", "10-support/01-scripts/synapse.py", "health"]
    )

    if "断链" in stdout:
        for line in stdout.split("\n"):
            if "断链" in line:
                print(f"   {line.strip()}")
                # 断链不阻止提交，仅警告
                return 0

    print("   ✅ 断链检查通过")
    return 0


def check_metadata():
    """检查元数据"""
    print("📋 检查元数据...")

    code, stdout, stderr = run_command(
        ["python3", "10-support/01-scripts/governance-check.py"]
    )

    if code != 0:
        print(f"   ⚠️ 治理检查有警告")
        return 0  # 不阻止提交

    print("   ✅ 元数据检查通过")
    return 0


def main():
    """主函数"""
    print("=" * 50)
    print("🔍 轻量级审计 - Pre-commit Hook")
    print("=" * 50)

    # 检查是否是 git 仓库
    git_dir = ROOT_DIR / ".git"
    if not git_dir.exists() and not (ROOT_DIR / ".git").is_dir():
        # 可能是 worktree 或其他情况
        try:
            subprocess.run(["git", "rev-parse", "--git-dir"], cwd=ROOT_DIR, capture_output=True, check=True)
        except:
            print("⚠️ 不是 git 仓库，跳过审计")
            return 0

    # 运行各项检查
    checks = [
        ("命名规范", check_naming_violations),
        ("断链", check_broken_links),
        ("元数据", check_metadata),
    ]

    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"   ❌ {name} 检查失败: {e}")
            results.append((name, -1))

    # 总结
    print("=" * 50)
    print("📊 检查完成")
    print("=" * 50)

    # 始终返回 0，不阻止提交（仅警告）
    return 0


if __name__ == "__main__":
    sys.exit(main())
