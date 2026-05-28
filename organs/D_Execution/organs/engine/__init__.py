from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
D_Execution 引擎模块 -- Agent执行引擎核心。

包含15+个模块,覆盖 A2A协议、Worker管理、认知总线、任务调度等。

模块列表:
    a2a_protocol.py             -- A2AProtocol, A2AProtocolError
    agent_cli_bootstrap.py      -- AgentCliBootstrap, spawn_agent_cli_process
    agent_daemon_base.py        -- AgentDaemonBase (内部基类)
    archetype_distiller.py      -- ArchetypeDistiller
    association_engine.py       -- AssociationEngine
    burndown_engine.py          -- BurndownEngine
    capability_catalog.py       -- CapabilityCatalog
    claude_worker.py            -- ClaudeWorker
    cli_avatar_worker.py        -- CliAvatarWorker
    cognition_bridge.py         -- CognitionBridge
    cognitive_bus.py            -- CognitiveBus
    federated_task_dispatcher.py -- FederatedTaskDispatcher
    gemini_worker.py            -- GeminiWorker

子包:
    dispatch/      -- 命令模式路由分发
    hatcher/       -- Agent孵化器
    lifecycle/     -- Swarm生命周期管理
    orchestration/ -- Vision执行器

清理决策 (2026-05-28): 原为空 __init__.py。现导出主要公共类。
注意: agent_daemon_base.py 作为内部基类,不直接导出;
      claude_worker/gemini_worker/cli_avatar_worker 有传递依赖,
      可能因 nucleus/Z-Microkernel/interfaces/domain_registry.py 的已知
      SyntaxError (from __future__ 未在文件开头) 导致导入失败,
      已用 try/except 保护。子包需直接从对应路径导入。
"""

# -- A2A Protocol --
from .a2a_protocol import A2AProtocol, A2AProtocolError

# -- Agent CLI --
from .agent_cli_bootstrap import AgentCliBootstrap, spawn_agent_cli_process

# -- Archetype --
from .archetype_distiller import ArchetypeDistiller

# -- Association Engine --
from .association_engine import AssociationEngine

# -- Burndown --
from .burndown_engine import BurndownEngine

# -- Capability --
from .capability_catalog import CapabilityCatalog

# -- Claude Worker (transitive deps may fail due to known domain_registry.py bug) --
try:
    from .claude_worker import ClaudeWorker
except (ImportError, SyntaxError):  # pragma: no cover
    ClaudeWorker = None

# -- CLI Avatar Worker (transitive deps may fail) --
try:
    from .cli_avatar_worker import CliAvatarWorker
except (ImportError, SyntaxError):  # pragma: no cover
    CliAvatarWorker = None

# -- Cognitive Bridge --
from .cognition_bridge import CognitionBridge

# -- Gemini Worker (transitive deps may fail due to known domain_registry.py bug) --
try:
    from .gemini_worker import GeminiWorker
except (ImportError, SyntaxError):  # pragma: no cover
    GeminiWorker = None

# -- Cognitive Bus (dynamic import may fail due to missing nucleus.Z_Spore.engine.env_resolver) --
try:
    from .cognitive_bus import CognitiveBus
except (ImportError, SyntaxError, ModuleNotFoundError):  # pragma: no cover
    CognitiveBus = None

# -- Federated Task Dispatcher --
from .federated_task_dispatcher import FederatedTaskDispatcher

__all__ = [
    # A2A
    "A2AProtocol",
    "A2AProtocolError",
    # Agent CLI
    "AgentCliBootstrap",
    "spawn_agent_cli_process",
    # Archetype
    "ArchetypeDistiller",
    # Association
    "AssociationEngine",
    # Burndown
    "BurndownEngine",
    # Capability
    "CapabilityCatalog",
    # Workers (with transitive dep protection)
    "ClaudeWorker",
    "GeminiWorker",
    # CLI Avatar
    "CliAvatarWorker",
    # Cognitive
    "CognitionBridge",
    "CognitiveBus",
    # Federated
    "FederatedTaskDispatcher",
]
