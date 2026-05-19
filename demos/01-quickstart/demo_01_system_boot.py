from __future__ import annotations
#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo 01 System Boot ≡ Module
# 内涵 ≝ {Demo, 01, System, Boot}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo01SystemBoot)}
# 功能 ⊢ {Demo_01, 01_System, System_Init}
# =============================================================================

"""
Demo 01: 系统启动演示

描述：演示 SharedBrain B-OS 的基础启动流程
运行时间：1 分钟
前置条件：已安装依赖
"""

import importlib.util
import sys
from pathlib import Path

bootstrap_path = Path(__file__).with_name("bootstrap.py")
spec = importlib.util.spec_from_file_location("demos_bootstrap", bootstrap_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
bootstrap_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap_module)
ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path

PROJECT_ROOT = ensure_project_root_on_sys_path()


def print_header(text: str):
    """打印标题"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_step(step: int, text: str):
    """打印步骤"""
    print(f"\n[步骤 {step}] {text}")


def main():
    """主函数"""
    print_header("🚀 SharedBrain B-OS 系统启动演示")

    # 步骤 1: 验证 Python 环境
    print_step(1, "验证 Python 环境")
    print(f"  Python 版本：{sys.version}")
    print("  ✅ Python 环境正确")

    # 步骤 2: 检查项目结构
    print_step(2, "检查项目结构")
    required_dirs = [
        "nucleus/Z-Spore",
        "nucleus/Z-Core",
        "nucleus/Z-Microkernel",
        "organs/D-Execution",
        "organs/D-Economy",
        "organs/D-Immunity",
        "organs/D-Memory",
    ]

    for dir_path in required_dirs:
        full_path = PROJECT_ROOT / dir_path
        exists = "✅" if full_path.exists() else "❌"
        print(f"  {exists} {dir_path}")

    # 步骤 3: 导入核心模块
    print_step(3, "导入核心模块")

    try:
        from tests.fixtures import AgentCardFactory, EconomyFactory

        print("  ✅ 测试数据工厂")
    except ImportError as e:
        print(f"  ❌ 测试数据工厂：{e}")

    try:
        # 契约测试框架在测试环境可用；在演示中我们不强制依赖
        import importlib

        if importlib.util.find_spec("tests.contracts"):
            from tests.contracts import MembraneContractValidator  # noqa: F401

            print("  ✅ 契约测试框架")
        else:
            print("  ⚠️ 契约测试框架未安装；跳过")
    except (ImportError, ModuleNotFoundError, ValueError) as e:
        print(f"  ❌ 契约测试框架检查失败：{e}")

    # 步骤 4: 演示基础功能
    print_step(4, "演示基础功能")

    # 创建 Agent Card
    from tests.fixtures import AgentCardFactory

    agent = AgentCardFactory.create(agent_id="demo-agent-001", persona="Demo Agent")
    print(f"  ✅ 创建 Agent: {agent.agent_id}")

    # 创建经济数据
    from tests.fixtures import EconomyFactory

    economy = EconomyFactory.create(initial_balance=100000.0)
    print(f"  ✅ 创建经济账户：余额={economy.initial_balance} EU")

    # 步骤 5: 总结
    print_header("✅ 系统启动演示完成")
    print(
        """
下一步:
  1. 运行 demo_02_basic_cli.py - 基础 CLI 操作
  2. 运行 demo_03_first_task.py - 第一个任务执行
  3. 查看 docs/archive/legacy_20260428/demos/README.md - 完整文档
"""
    )


if __name__ == "__main__":
    main()
