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
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo 02 Basic Cli ≡ CLI
# 内涵 ≝ {Demo, 02, Basic, Cli}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Demo02BasicCli)}
# 功能 ⊢ {Demo_02, 02_Basic, Basic_Init}
# =============================================================================

"""
Demo 02: 基础 CLI 操作演示

描述：演示 SharedBrain B-OS 的基础 CLI 操作
运行时间：2 分钟
前置条件：已完成系统启动
"""

import importlib.util
import time
from pathlib import Path

bootstrap_path = Path(__file__).with_name("bootstrap.py")
spec = importlib.util.spec_from_file_location("demos_bootstrap", bootstrap_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
bootstrap_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap_module)
ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()


def print_header(text: str):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_step(step: int, text: str):
    print(f"\n[步骤 {step}] {text}")


def main():
    print_header("🖥️ SharedBrain B-OS 基础 CLI 操作演示")

    # 步骤 1: BOS-URI 路由演示
    print_step(1, "BOS-URI 路由演示")

    from tests.contracts import BOSURIContractValidator

    validator = BOSURIContractValidator()

    test_uris = [
        "bos://agent/kiro-cli/start",
        "bos://tool/docker/ps",
        "bos://execution/status",
        "bos://economy/ledger/balance",
    ]

    for uri in test_uris:
        result = validator.validate_uri_format(uri)
        status = "✅" if result.passed else "❌"
        print(f"  {status} {uri}")

    # 步骤 2: 细胞膜契约验证
    print_step(2, "细胞膜契约验证")

    from tests.contracts import MembraneContractValidator

    validator = MembraneContractValidator()

    # 验证示例代码
    sample_code = """
class MyOrgan(BaseMembrane):
    def __init__(self):
        self._constraint_check("init")

    def process(self, data):
        if not data:
            raise ValueError("No data")
        return self._process(data)
"""

    result = validator.validate(sample_code, "MyOrgan")
    print(f"  验证结果：{'✅ 通过' if result.passed else '⚠️ 有警告'}")
    print(f"  违反项：{len(result.violations)}")

    # 步骤 3: 数据工厂演示
    print_step(3, "测试数据工厂演示")

    from tests.fixtures import (
        AgentCardFactory,
        EconomyFactory,
        ImmunityFactory,
        MemoryFactory,
        TaskRequestFactory,
    )

    # 生成各种测试数据
    agent = AgentCardFactory.create()
    print(f"  ✅ Agent: {agent.agent_id}")

    task = TaskRequestFactory.create()
    print(f"  ✅ Task: {task.task_id}")

    economy = EconomyFactory.with_transactions(5)
    print(f"  ✅ Economy: {len(economy.transactions)} 交易")

    memory = MemoryFactory.private_memory({"key": "value"})
    print(f"  ✅ Memory: {memory.layer} 层")

    immunity = ImmunityFactory.suspicious_agent(3)
    print(f"  ✅ Immunity: 评分={immunity.violation_score}")

    # 步骤 4: 契约测试演示
    print_step(4, "契约测试演示")

    from tests.contracts import (
        MetabolicContractValidator,
        SymphonyContractValidator,
    )

    # 交响乐契约
    symphony = SymphonyContractValidator()
    phases = ["anchoring", "scaffolding", "implementation", "polishing"]
    result = symphony.validate_phase_sequence(phases)
    print(f"  ✅ 交响乐协议：{'通过' if result.passed else '失败'}")

    # 代谢契约
    metabolic = MetabolicContractValidator()
    result = metabolic.validate(
        balance=100000.0,
        transactions=[
            {"type": "debit", "amount": -1.0, "timestamp": time.time()},
            {"type": "credit", "amount": 100.0, "timestamp": time.time()},
        ],
    )
    print(f"  ✅ 代谢契约：{'通过' if result.passed else '失败'}")

    # 总结
    print_header("✅ CLI 操作演示完成")
    print(
        """
下一步:
  1. 运行 demo_03_first_task.py - 第一个任务执行
  2. 查看 docs/archive/legacy_20260428/demos/02-core-scenarios/ - 核心场景
  3. 运行 ./RUN_ALL.sh - 运行所有 Demo
"""
    )


if __name__ == "__main__":
    main()
