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
# Spawn Child Instance ≡ Module
# 内涵 ≝ {Spawn, Child, Instance}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, SpawnChildInstance)}
# 功能 ⊢ {Spawn_Child, Child_Instance, Instance_Init}
# =============================================================================

"""
示例：使用 OrganIncubator 生成子实例

这个示例演示了如何使用 B-OS 的繁殖能力：
1. 创建孵化器
2. 启动子实例
3. 监控子实例状态
4. 终止子实例

运行方式：
    python docs/archive/legacy_20260428/examples/spawn_child_instance.py
"""

import sys
import time
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from organs.D_Genesis.organs.organ_incubator import OrganIncubator


def main():
    """演示 B-OS 繁殖能力的完整流程。"""

    print("=" * 60)
    print("SharedBrain B-OS 繁殖能力演示")
    print("=" * 60)

    # 1. 创建孵化器
    print("\n📝 步骤 1: 创建 OrganIncubator...")
    incubator = OrganIncubator()
    print("✅ 孵化器已初始化")

    # 2. 准备配置
    print("\n📝 步骤 2: 准备子实例配置...")
    config = {
        "port": 8081,
        "memory_limit": "512M",
        "organs": ["swarm", "knowledge_graph", "metabolic_monitor"],
    }
    print(f"✅ 配置准备完成: {config}")

    # 3. 启动子实例
    print("\n📝 步骤 3: 启动子实例...")
    try:
        child_pid = incubator.spawn_instance(config)
        print(f"✅ 子实例已启动，PID: {child_pid}")
    except (OSError, RuntimeError) as e:
        print(f"❌ 启动失败: {e}")
        return 1

    # 4. 监控子实例
    print("\n📝 步骤 4: 监控子实例状态...")
    time.sleep(2)  # 等待子实例初始化

    children = incubator.list_child_instances()
    print(f"✅ 当前运行 {len(children)} 个子实例")

    for child in children:
        print(f"   - PID: {child['pid']}")
        print(f"     端口: {child['config']['port']}")
        print(f"     状态: {child['status']}")
        print(f"     启动时间: {child['started_at']}")

    # 5. 等待一段时间
    print("\n📝 步骤 5: 子实例运行中...")
    print("   (等待 5 秒...)")
    time.sleep(5)

    # 再次检查状态
    children = incubator.list_child_instances()
    if children:
        print(f"✅ 子实例仍在运行，PID: {children[0]['pid']}")

    # 6. 终止子实例
    print("\n📝 步骤 6: 终止子实例...")
    success = incubator.terminate_child_instance(child_pid)

    if success:
        print("✅ 子实例已优雅终止")
    else:
        print("⚠️  终止遇到问题")

    # 7. 验证清理
    print("\n📝 步骤 7: 验证清理...")
    children = incubator.list_child_instances()
    print(f"✅ 剩余子实例数量: {len(children)}")

    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
