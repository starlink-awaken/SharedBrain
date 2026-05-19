from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.1
Owner: '@Sage'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-05_llm_interface_standard.md
Layer: L3
---
"""


import logging

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

# 🎒 系统能力清单 (System Inventory - SI-01)
# 职责: 在“附身模式”下，向宿主 Agent 暴露 B-OS 的物理肌肉与可用接口。


class SystemInventory(BaseMembrane):
    def __init__(self) -> None:
        super().__init__()
        self.capabilities: dict[str, dict[str, str | list[str]]] = {}

    def register(self, name: str, description: str, methods: list[str]) -> None:
        self.capabilities[name] = {"desc": description, "interfaces": methods}

    def expose_to_agent(self) -> None:
        """生成一份格式化的清单，供 AI Agent 瞬间理解其可调用的物理力量"""
        _log.info("\n" + "🛠️" * 20)
        _log.info("🎒 B-OS 物理能力清单 (System Inventory)")
        _log.info("🛠️" * 20)
        for _name, _info in self.capabilities.items():
            _log.info("\n[Capability: {name}]")
            _log.info("  └─ Description: {info['desc']}")
            _log.info("  └─ Interfaces: {', '.join(info['interfaces'])}")
        _log.info("\n" + "🛠️" * 20)


# 实例化
Inventory = SystemInventory()

# 初始注册
Inventory.register(
    "Toolkit",
    "底层物理 I/O 与 拓扑审计工具。",
    ["scribe_node", "get_topology", "verify_membrane", "etch_membrane"],
)
Inventory.register("EnvResolver", "物理路径到逻辑别名的映射器。", ["resolve", "get_root"])
Inventory.register(
    "LifeCompiler",
    "从 DNA 分化功能域的核心引擎。",
    ["compile_dna", "differentiate_domain", "incubate_organ"],
)
