#!/usr/bin/env python3
"""
Git Hooks 安装脚本

功能:
- 安装 pre-commit 和 pre-push hooks
- 创建符号链接

使用:
    python3 install-hooks.py
    python3 install-hooks.py --uninstall
"""

import os
import sys
import argparse
from pathlib import Path

HOOKS_DIR = Path(__file__).parent.absolute()
GIT_HOOKS_DIR = Path(".git/hooks")

HOOKS = {
    "pre-commit": "pre-commit-audit.py",
    "pre-push": "pre-push-audit.py",
}


def install():
    """安装 hooks"""
    print("🔧 安装 Git Hooks...")

    # 确保 hooks 目录存在
    if not GIT_HOOKS_DIR.exists():
        print(f"❌ .git/hooks 目录不存在")
        return False

    for hook_name, script_name in HOOKS.items():
        hook_path = GIT_HOOKS_DIR / hook_name
        script_path = HOOKS_DIR / script_name

        if not script_path.exists():
            print(f"❌ 脚本不存在: {script_path}")
            continue

        # 创建 hook 脚本
        hook_content = f"""#!/usr/bin/env python3
import sys
import os

# 添加项目根目录到路径
os.chdir("{Path.cwd()}")
sys.path.insert(0, "{HOOKS_DIR}")

exec(open("{script_path}").read())
"""

        try:
            with open(hook_path, "w") as f:
                f.write(hook_content)
            os.chmod(hook_path, 0o755)
            print(f"   ✅ 已安装: {hook_name}")
        except Exception as e:
            print(f"   ❌ 安装失败: {hook_name} - {e}")
            return False

    print("\n✅ Git Hooks 安装完成!")
    return True


def uninstall():
    """卸载 hooks"""
    print("🗑️ 卸载 Git Hooks...")

    for hook_name in HOOKS.keys():
        hook_path = GIT_HOOKS_DIR / hook_name

        if hook_path.exists():
            try:
                hook_path.unlink()
                print(f"   ✅ 已删除: {hook_name}")
            except Exception as e:
                print(f"   ❌ 删除失败: {hook_name} - {e}")
                return False

    print("\n✅ Git Hooks 卸载完成!")
    return True


def status():
    """查看 hooks 状态"""
    print("📋 Git Hooks 状态:")
    print("=" * 40)

    for hook_name in HOOKS.keys():
        hook_path = GIT_HOOKS_DIR / hook_name

        if hook_path.exists():
            print(f"   ✅ {hook_name} - 已安装")
        else:
            print(f"   ❌ {hook_name} - 未安装")


def main():
    parser = argparse.ArgumentParser(description="Git Hooks 安装脚本")
    parser.add_argument("--uninstall", action="store_true", help="卸载 hooks")
    parser.add_argument("--status", action="store_true", help="查看状态")
    args = parser.parse_args()

    if args.uninstall:
        uninstall()
    elif args.status:
        status()
    else:
        install()


if __name__ == "__main__":
    main()
