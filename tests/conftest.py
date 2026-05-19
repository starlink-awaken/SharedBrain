from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Conftest ≡ Test
# 内涵 ≝ {Conftest}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, Conftest)}
# 功能 ⊢ {Init_Conftest, Execute_Conftest, Validate_Conftest}
# =============================================================================



import importlib
import os
import sqlite3
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).parent.parent


def pytest_configure(config):
    """Register custom pytest markers."""
    os.environ.setdefault("BOS_ROOT", str(PROJECT_ROOT))
    os.environ.setdefault("BOS_TEST_MODE", "1")
    os.environ.setdefault("BOS_AUDIT_DB", ":memory:")
    ensure_legacy_test_paths_on_sys_path(PROJECT_ROOT)

    # ---------------------------------------------------------------------------
    # Pre-cache real nucleus packages so pytest's prepend-import mode cannot shadow
    # them with tests/unit/nucleus/ (which has __init__.py and would otherwise take
    # priority when tests/unit/ is inserted at sys.path[0] during collection).
    # sys.modules is checked BEFORE sys.path, so once these are cached here the
    # shadow package can never win a later lookup.
    # ---------------------------------------------------------------------------
    try:
        import nucleus as _n  # noqa: F401
        import nucleus.Z_Microkernel as _nzm  # noqa: F401
        import nucleus.Z_Spore.interfaces as _ni  # noqa: F401
        import nucleus.Z_Spore.interfaces.exceptions  # noqa: F401
    except ImportError:
        pass  # nucleus may have issues; individual test suites will surface them

    # Pre-cache the organs top-level package so it's resolvable regardless of what
    # pytest's prepend mode adds to sys.path during collection of nucleus tests.
    try:
        import organs as _organs  # noqa: F401
    except ImportError:
        pass

    config.addinivalue_line(
        "markers", "chaos: mark test as chaos engineering test"
    )
    config.addinivalue_line(
        "markers", "benchmark: mark test as performance benchmark"
    )
ensure_legacy_test_paths_on_sys_path = importlib.import_module(
    "tests.unit.bootstrap"
).ensure_legacy_test_paths_on_sys_path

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
        "data/db/core",
        "data/db/organs",
        "data/organs",
        "data/archive",
        "config/core",
        "logs",
    ]
    for d in required_dirs:
        (sandbox_dir / d).mkdir(parents=True, exist_ok=True)

    yield sandbox_dir


@pytest.fixture(autouse=True)
def _restore_singletons(monkeypatch):
    """强制重置单例状态的 fixture"""
    reset_bos_singletons()
    yield


def _resolve_runtime_attr(module_names: tuple[str, ...], attr_name: str) -> object | None:
    """Resolve a runtime attribute from the first available module."""
    for module_name in module_names:
        try:
            module = importlib.import_module(module_name)
        except ImportError:
            continue
        attr = getattr(module, attr_name, None)
        if attr is not None:
            return attr
    return None


def _reset_runtime_singleton(
    target_modules: tuple[str, ...],
    target_attr: str,
    provider_modules: tuple[str, ...],
    provider_attr: str,
) -> None:
    """Replace a module-level singleton with a fresh instance from a provider."""
    targets = [
        module
        for module_name in target_modules
        if (module := sys.modules.get(module_name)) is not None and hasattr(module, target_attr)
    ]
    if not targets:
        return

    factory = _resolve_runtime_attr(provider_modules, provider_attr)
    if factory is None:
        return

    replacement = factory()
    for module in targets:
        setattr(module, target_attr, replacement)


def _reset_class_singleton_attr(
    module_names: tuple[str, ...],
    class_name: str,
    singleton_attr: str = "_instance",
) -> None:
    """Set a class-level singleton attribute to None."""
    for module_name in module_names:
        module = sys.modules.get(module_name)
        if module is None:
            continue
        cls = getattr(module, class_name, None)
        if cls is None or not hasattr(cls, singleton_attr):
            continue
        setattr(cls, singleton_attr, None)


def _clear_module_dict_attr(
    module_names: tuple[str, ...],
    attr_name: str,
    *,
    close_sqlite_connections: bool = False,
) -> None:
    """Clear a dict-type attribute on loaded modules."""
    for module_name in module_names:
        module = sys.modules.get(module_name)
        if module is None:
            continue
        mapping = getattr(module, attr_name, None)
        if not isinstance(mapping, dict):
            continue
        if close_sqlite_connections:
            for value in list(mapping.values()):
                if isinstance(value, sqlite3.Connection):
                    try:
                        value.close()
                    except sqlite3.Error:
                        pass
        mapping.clear()


def _reset_core_singletons() -> None:
    """Reset ProjectPaths, TraceProvider, SynapseRegistry and routing singletons."""
    paths_mod = sys.modules.get("nucleus.Z_Microkernel.organs.paths")
    if paths_mod and hasattr(paths_mod, "ProjectPaths"):
        paths_mod.ProjectPaths.reset()

    trace_mod = sys.modules.get("nucleus.Z_Microkernel.infrastructure.storage.trace_provider")
    if trace_mod and hasattr(trace_mod, "reset_tracer"):
        trace_mod.reset_tracer()

    reg_mod = sys.modules.get("nucleus.Z_Microkernel.mesh.synapse.registry")
    if reg_mod:
        reg_mod._global_registry = None

    router_singleton_mod = sys.modules.get("nucleus.Z_Microkernel.mesh.synapse.router")
    if router_singleton_mod:
        router_singleton_mod._global_router = None

    node_registry_mod = sys.modules.get("nucleus.Z_Microkernel.mesh.discovery.node_registry")
    if node_registry_mod:
        node_registry_mod._registry_instance = None


def _reset_fact_graph_module() -> None:
    """Reset FactGraph module and legacy fact_graph alias."""
    fact_graph_module = sys.modules.get("organs.D_Memory.organs.fact_graph")
    if fact_graph_module is not None:
        if hasattr(fact_graph_module, "reset_graph"):
            fact_graph_module.reset_graph()
        elif hasattr(fact_graph_module, "_fact_graph_singleton"):
            fact_graph_module._fact_graph_singleton = None
            if hasattr(fact_graph_module, "_fact_graph_overrides"):
                fact_graph_module._fact_graph_overrides.clear()

        lazy_graph_proxy = getattr(fact_graph_module, "_LazyFactGraphProxy", None)
        if lazy_graph_proxy is not None:
            fact_graph_module.Graph = lazy_graph_proxy()
        else:
            fact_graph_factory = getattr(fact_graph_module, "FactGraph", None)
            if fact_graph_factory is not None:
                fact_graph_module.Graph = fact_graph_factory()

    legacy_fact_graph_module = sys.modules.get("fact_graph")
    if legacy_fact_graph_module is not None:
        if fact_graph_module is not None and hasattr(fact_graph_module, "Graph"):
            legacy_fact_graph_module.Graph = fact_graph_module.Graph
        else:
            fact_graph_factory = _resolve_runtime_attr(
                ("organs.D_Memory.organs.fact_graph",),
                "FactGraph",
            )
            if fact_graph_factory is not None:
                legacy_fact_graph_module.Graph = fact_graph_factory()


def _reset_routing_singletons() -> None:
    """Reset Coordinator and Router singletons."""
    _reset_runtime_singleton(
        ("execution_coordinator", "organs.D_Execution.organs.execution_coordinator"),
        "Coordinator",
        ("organs.D_Execution.organs.execution_coordinator",),
        "ExecutionCoordinator",
    )
    router_module = sys.modules.get("nucleus.Z_Microkernel.organs.uri_router")
    if router_module is not None:
        if hasattr(router_module, "_router_singleton"):
            router_module._router_singleton = None
        lazy_router_proxy = getattr(router_module, "_LazyRouterProxy", None)
        if lazy_router_proxy is not None:
            router_module.Router = lazy_router_proxy()
    _reset_runtime_singleton(
        (
            "uri_router",
            "nucleus.Z_Spore.engine.uri_router",
            "nucleus.Z_Microkernel.mesh.routing.uri_router",
        ),
        "Router",
        (
            "nucleus.Z_Microkernel.mesh.routing.uri_router",
            "nucleus.Z_Spore.engine.uri_router",
            "nucleus.Z_Microkernel.organs.uri_router",
        ),
        "URIRouter",
    )


def reset_bos_singletons() -> None:
    """[Mechanism] 强制重置系统内所有已加载的单例状态。

    此函数可在测试用例中手动调用，或由 _restore_singletons fixture 自动调用。
    """
    _reset_core_singletons()
    _reset_fact_graph_module()
    _reset_routing_singletons()

    # 5. PersistenceProvider 队列重置
    pp_mod = sys.modules.get("nucleus.Z_Microkernel.infrastructure.storage.persistence_provider")
    if pp_mod:
        if hasattr(pp_mod, "PersistenceProvider"):
            pp_mod.PersistenceProvider.reset_queues()
    _clear_module_dict_attr(
        ("nucleus.Z_Microkernel.engine.persistence_provider",),
        "_queues",
    )
    _clear_module_dict_attr(
        ("nucleus.Z_Microkernel.engine.persistence_provider",),
        "_MEMORY_CONNECTIONS",
        close_sqlite_connections=True,
    )

    # 6. EnvResolver 重置
    _reset_class_singleton_attr(
        (
            "nucleus.Z_Spore.engine.env_resolver",
            "nucleus.Z_Microkernel.engine.env_resolver",
        ),
        "EnvResolver",
    )

    # 7. MetaProtocolService 重置
    _reset_class_singleton_attr(
        (
            "nucleus.Z_Microkernel.organs.meta_protocol.service",
            "nucleus.Z_Microkernel.organs.dynamic_loader_helpers",
        ),
        "MetaProtocolService",
    )

    # 8. EnergyLedger 重置
    ledger_mod = sys.modules.get("organs.D_Economy.organs.energy_ledger")
    if ledger_mod:
        if hasattr(ledger_mod, "reset_ledger"):
            ledger_mod.reset_ledger()


# ---------------------------------------------------------------------------
# Layer-import enforcement: nucleus must never import organs at module level.
# This is a NON-BLOCKING session-finish hook — it prints warnings only.
# Hard enforcement lives in tests/unit/nucleus/test_layer_enforcement.py.
# ---------------------------------------------------------------------------
import pathlib as _pathlib  # noqa: E402
import re as _re  # noqa: E402 (module-level import after fixtures is intentional)

_NUCLEUS_MODULES = _re.compile(r"^nucleus\.")


def pytest_sessionfinish(session, exitstatus):  # noqa: ARG001
    """Detect nucleus modules that imported organs at module level (layer violation)."""
    violations = []
    for mod_name, mod in list(sys.modules.items()):
        if not _NUCLEUS_MODULES.match(mod_name):
            continue
        if mod is None or not hasattr(mod, "__file__"):
            continue
        try:
            source_file = getattr(mod, "__file__", "") or ""
            if not source_file.endswith(".py"):
                continue
            # Skip symlinks that resolve outside nucleus/ — organs files
            # symlinked into nucleus are NOT genuine layer violations.
            src_path = _pathlib.Path(source_file)
            try:
                if _pathlib.Path(str(PROJECT_ROOT / "nucleus")) not in src_path.resolve().parents:
                    continue
            except OSError:
                continue
            src = _pathlib.Path(source_file).read_text(errors="ignore")
            lines = src.split("\n")
            in_function = False
            for lineno, line in enumerate(lines, 1):
                stripped = line.lstrip()
                if stripped.startswith(("def ", "async def ", "class ")):
                    in_function = True
                if not in_function and _re.match(r"^from organs\.|^import organs\.", stripped):
                    if "# noqa" not in line and "TYPE_CHECKING" not in line:
                        violations.append(f"{mod_name}:{lineno}: {stripped[:80]}")
        except Exception:  # noqa: BLE001
            pass

    if violations:
        print(f"\n\u26a0\ufe0f  LAYER VIOLATIONS DETECTED ({len(violations)}):")
        for v in violations[:10]:
            print(f"  {v}")
