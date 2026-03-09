"""
---
Type: Module
Status: ACTIVE
Version: 1.4.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Summary: 'Global pytest configuration and fixtures for test isolation, singleton reset, and queue management.'
---
"""

import importlib
import os
import shutil
import sys
from pathlib import Path

import pytest

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Add underscored alias for imports
sys.path.insert(0, str(PROJECT_ROOT / "nucleus"))

# Add nucleus/organs to sys.path for legacy imports
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Microkernel/infrastructure"))
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Spore/init"))
sys.path.insert(0, str(PROJECT_ROOT / "nucleus/Z-Spore/engine"))

# Add config/ to sys.path
sys.path.insert(0, str(PROJECT_ROOT / "config"))

# Add devtools rules to path
sys.path.insert(0, str(PROJECT_ROOT / "bin/devtools/rules"))

for domain in [
    "D-Economy",
    "D-Execution",
    "D-Genesis",
    "D-Immunity",
    "D-Memory",
    "D-Excretion",
    "D-Gateway",
]:
    sys.path.insert(0, str(PROJECT_ROOT / "organs" / domain / "organs"))


@pytest.fixture(scope="session", autouse=True)
def global_test_root(tmp_path_factory):
    """创建全局会话级的虚拟根目录"""
    root = tmp_path_factory.mktemp("bos_root")
    return root


@pytest.fixture(autouse=True)
def bos_sandbox(global_test_root, monkeypatch):
    """为每个测试用例注入独立的隔离沙盒环境"""
    # 为每个测试用例创建其独立的运行子目录
    test_full_name = os.environ.get("PYTEST_CURRENT_TEST", "test").split(" ")[0]
    # Clean up name for directory usage
    test_name = test_full_name.replace("/", "_").replace("::", "_").split("[")[0]
    sandbox_dir = global_test_root / test_name
    sandbox_dir.mkdir(parents=True, exist_ok=True)

    # 注入环境变量
    monkeypatch.setenv("BOS_ROOT", str(sandbox_dir))

    # 创建标准子目录结构
    required_dirs = [
        "nucleus/Z-Microkernel/data",
        "organs/D-Memory/data",
        "organs/D-Economy/data",
        "organs/D-Execution/data",
        "organs/D-Gateway/data",
        "logs",
    ]
    for d in required_dirs:
        (sandbox_dir / d).mkdir(parents=True, exist_ok=True)

    yield sandbox_dir


@pytest.fixture(autouse=True)
def _restore_singletons(monkeypatch):
    """强制重置单例状态"""
    # 0. ProjectPaths 重置 (必须最先执行)
    paths_mod = sys.modules.get("nucleus.Z_Microkernel.organs.paths")
    if paths_mod:
        if hasattr(paths_mod, "ProjectPaths"):
            paths_mod.ProjectPaths.reset()

    # 1. TraceProvider 重置
    trace_mod = sys.modules.get("nucleus.Z_Microkernel.infrastructure.storage.trace_provider")
    if trace_mod:
        if hasattr(trace_mod, "TraceProvider"):
            from nucleus.Z_Microkernel.infrastructure.storage.trace_provider import TraceProvider

            # 重置 Tracer
            trace_mod.Tracer = TraceProvider(mode=os.environ.get("BOS_TRACE_MODE", "sqlite"))
            new_tracer = trace_mod.Tracer

            # 替换所有已加载的项目模块中引用的 Tracer (避免破坏 hypothesis 等第三方库)
            for name, mod in list(sys.modules.items()):
                if mod and (
                    name.startswith("nucleus")
                    or name.startswith("organs")
                    or name.startswith("bin")
                ):
                    if hasattr(mod, "Tracer"):
                        setattr(mod, "Tracer", new_tracer)

    # 2. SynapseRegistry 重置
    reg_mod = sys.modules.get("nucleus.Z_Microkernel.mesh.synapse.registry")
    if reg_mod:
        reg_mod._global_registry = None

    # 3. FactGraph 重置
    graph_mod = sys.modules.get("fact_graph")
    if graph_mod:
        if hasattr(graph_mod, "Graph"):
            from fact_graph import FactGraph

            graph_mod.Graph = FactGraph()

    # 4. ExecutionCoordinator 重置
    router_mod = sys.modules.get("uri_router")
    if router_mod and hasattr(router_mod, "Router"):
        from uri_router import URIRouter

        router_mod.Router = URIRouter()

    coord_mod = sys.modules.get("execution_coordinator")
    if coord_mod and hasattr(coord_mod, "Coordinator"):
        from execution_coordinator import ExecutionCoordinator

        coord_mod.Coordinator = ExecutionCoordinator()

    # 5. PersistenceProvider 队列重置
    pp_mod = sys.modules.get("nucleus.Z_Microkernel.infrastructure.storage.persistence_provider")
    if pp_mod:
        if hasattr(pp_mod, "PersistenceProvider"):
            pp_mod.PersistenceProvider.reset_queues()

    yield
