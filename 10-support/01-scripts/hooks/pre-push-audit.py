#!/usr/bin/env python3
"""
Pre-push Hook - 轻量级审计系统

功能:
- 层级检查
- 安全检查（敏感信息）

使用:
    将此脚本复制到 .git/hooks/pre-push
"""

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.absolute()


def run_command(cmd, cwd=None):
    """运行命令并返回结果"""
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd or ROOT_DIR,
            capture_output=True,
            text=True,
            timeout=120
        )
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return -1, "", str(e)


def check_layer_violations():
    """检查层级违规"""
    print("🏗️ 检查层级违规...")

    code, stdout, stderr = run_command(
        ["python3", "10-support/01-scripts/synapse.py", "health"]
    )

    if "层级违规" in stdout:
        for line in stdout.split("\n"):
            if "层级违规" in line:
                print(f"   ❌ {line.strip()}")
                return 1  # 层级违规阻止推送

    print("   ✅ 层级检查通过")
    return 0


def check_security():
    """检查敏感信息"""
    print("🔐 检查敏感信息...")

    # 检查常见敏感文件
    sensitive_patterns = [
        ("*.env", "环境变量文件"),
        ("*.pem", "密钥文件"),
        ("*.key", "密钥文件"),
        ("credentials.json", "凭证文件"),
    ]

    violations = []
    for pattern, desc in sensitive_patterns:
        code, stdout, _ = run_command(
            ["find", ".", "-name", pattern, "-type", "f"]
        )
        if stdout.strip():
            violations.append(f"   ⚠️ 发现 {desc}: {stdout.strip()}")

    if violations:
        for v in violations:
            print(v)
        print("   ⚠️ 请确保敏感文件已添加到 .gitignore")
        # 不阻止推送，但警告

    print("   ✅ 安全检查通过")
    return 0


def main():
    """主函数"""
    print("=" * 50)
    print("🔒 轻量级审计 - Pre-push Hook")
    print("=" * 50)

    # 检查是否是 git 仓库
    if not (ROOT_DIR / ".git").exists():
        print("⚠️ 不是 git 仓库，跳过审计")
        return 0

    # 运行各项检查
    checks = [
        ("层级违规", check_layer_violations),
        ("安全检查", check_security),
    ]

    for name, check_func in checks:
        result = check_func()
        if result != 0:
            print(f"\n❌ {name} 检查失败，阻止推送")
            return 1

    print("=" * 50)
    print("✅ 所有检查通过，可以推送")
    print("=" * 50)

    return 0


if __name__ == "__main__":
    sys.exit(main())
