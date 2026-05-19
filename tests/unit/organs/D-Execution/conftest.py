from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Conftest ≡ Test
# 内涵 ≝ {Conftest}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, Conftest)}
# 功能 ⊢ {Init_Conftest, Execute_Conftest, Validate_Conftest}
# =============================================================================

"""
Conftest for D-Execution swarm unit tests.

Exposes a pytest bootstrap hook that installs lightweight stubs for the
legacy and canonical BaseMembrane import paths before local test modules are
collected, without mutating import state merely by importing this file.
"""


import importlib
import os
import sys
import types
from pathlib import Path

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)

# ---------------------------------------------------------------------------
# Minimal BaseMembrane stub — only used if the real module is unavailable
# ---------------------------------------------------------------------------


class BaseMembrane:
    """
    Lightweight stub for BaseMembrane used only in unit tests.
    Provides the minimal interface that Hatcher, SporeRegistry, and
    SwarmLifecycleManager rely on:  __init__(metadata_path), initialize(),
    shutdown(), and call() dispatch.
    """

    def __init__(self, metadata_path: str = "unknown") -> None:
        self.metadata_path = metadata_path
        self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

    def initialize(self) -> None:  # noqa: D102
        pass

    def shutdown(self) -> None:  # noqa: D102
        pass

    def call(self, action: str, params: dict | None = None) -> dict:
        handler = getattr(self, f"_handle_{action}", None)
        if handler is None:
            raise NotImplementedError(f"No handler for action '{action}'")
        return handler(params or {})


# ---------------------------------------------------------------------------
# _ProjectPaths stub (used by base_membrane.py at import time)
# ---------------------------------------------------------------------------


class _ProjectPaths:
    """Stub for nucleus.Z_Microkernel.organs.paths.ProjectPaths."""

    @classmethod
    def _current_root(cls) -> Path:
        return Path(os.environ.get("BOS_ROOT", "."))

    @classmethod
    def get_root(cls) -> Path:
        return cls._current_root()

    @classmethod
    def get_db_path(cls, organ_name: str = "", db_name: str = "main.db") -> Path:
        db_path = cls._current_root() / "data" / "db" / "organs" / organ_name / db_name
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return db_path

    @classmethod
    def get_core_db_path(cls, db_name: str = "main.db") -> Path:
        db_path = cls._current_root() / "data" / "db" / "core" / db_name
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return db_path

    @classmethod
    def get_log_path(cls, log_type: str = "", log_name: str = "out.log") -> Path:
        log_path = cls._current_root() / "logs" / log_type / log_name
        log_path.parent.mkdir(parents=True, exist_ok=True)
        return log_path

    @classmethod
    def get_config_path(cls, config_name: str = "", env: str | None = None) -> Path:
        return cls._current_root() / "config" / config_name

    @classmethod
    def get_pid_path(cls, process_name: str = "") -> Path:
        pid_path = cls._current_root() / "run" / f"{process_name}.pid"
        pid_path.parent.mkdir(parents=True, exist_ok=True)
        return pid_path

    @classmethod
    def get_lock_path(cls, lock_name: str = "") -> Path:
        lock_path = cls._current_root() / "run" / f"{lock_name}.lock"
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        return lock_path

    @classmethod
    def get_tmp_path(cls, tmp_name: str = "") -> Path:
        tmp_path = cls._current_root() / "tmp" / tmp_name
        tmp_path.parent.mkdir(parents=True, exist_ok=True)
        return tmp_path

    @classmethod
    def reset(cls) -> None:
        """No-op reset for test stub compatibility with global conftest."""


# ---------------------------------------------------------------------------
# IOrgan stub (needed by nucleus.interfaces)
# ---------------------------------------------------------------------------


class _IOrgan:
    """Minimal IOrgan abstract base stub."""


class _ISecurity:
    """Minimal ISecurity stub for suites that import security interfaces during collection."""


_COMPAT_INTERFACE_SUBMODULES = (
    "lineage_governance",
    "plugin_interface",
    "possession",
    "structured_error",
    "swarm",
    "synapse",
    "worker_context",
)


def _install_nucleus_interfaces_alias(project_root: Path) -> None:
    """Bind the deprecated ``nucleus.interfaces`` name to the canonical package."""
    try:
        interfaces_mod = importlib.import_module("nucleus.Z_Spore.interfaces")
    except ImportError:
        ni = types.ModuleType("nucleus.interfaces")
        ni.__path__ = [str(project_root / "nucleus" / "interfaces")]
        ni.__package__ = "nucleus.interfaces"
        ni.IOrgan = _IOrgan
        ni.ISecurity = _ISecurity
        sys.modules["nucleus.interfaces"] = ni
        return

    sys.modules["nucleus.interfaces"] = interfaces_mod
    nucleus_pkg = sys.modules.get("nucleus")
    if nucleus_pkg is not None:
        nucleus_pkg.interfaces = interfaces_mod

    for submodule in _COMPAT_INTERFACE_SUBMODULES:
        alias_name = f"nucleus.interfaces.{submodule}"
        if alias_name in sys.modules:
            continue
        try:
            sys.modules[alias_name] = importlib.import_module(
                f"nucleus.Z_Spore.interfaces.{submodule}"
            )
        except ImportError:
            continue


# ---------------------------------------------------------------------------
# Inject stubs into sys.modules BEFORE any test module imports the organs
# ---------------------------------------------------------------------------


def _inject_stubs() -> None:
    """
    Pre-register stub modules to break the circular import:

        base_membrane.py  →  nucleus.Z_Microkernel.organs.paths
            ↑                         ↓
        nucleus.Z_Microkernel.organs.__init__  (imports BaseMembrane)

    By registering both BaseMembrane import paths in sys.modules with our
    stub BEFORE the real module executes, subsequent imports from either the
    legacy gateways path or the canonical organs path will pull from the
    shared stub class and skip the circular chain.
    """

    _PROJECT_ROOT = ensure_project_root_on_sys_path()
    root_str = str(_PROJECT_ROOT)

    # Ensure BOS_ROOT points to the real project root so that modules that
    # use os.environ.get("BOS_ROOT", os.getcwd()) to locate source files
    # (e.g. organs/D_Immunity/organs/syntax_auditor._load_base_membrane)
    # resolve correctly during test collection regardless of working directory.
    os.environ.setdefault("BOS_ROOT", root_str)

    real_microkernel_modules = (
        "nucleus.Z_Microkernel",
        "nucleus.Z_Microkernel.gateways",
        "nucleus.Z_Microkernel.gateways.base_membrane",
        "nucleus.Z_Microkernel.infrastructure",
        "nucleus.Z_Microkernel.infrastructure.instance_registry",
        "nucleus.Z_Microkernel.organs",
        "nucleus.Z_Microkernel.organs.paths",
        "nucleus.Z_Microkernel.organs.base_membrane",
    )
    try:
        for module_name in real_microkernel_modules:
            importlib.import_module(module_name)
    except ImportError:
        pass
    else:
        if "nucleus.interfaces" not in sys.modules:
            _install_nucleus_interfaces_alias(_PROJECT_ROOT)
        try:
            importlib.import_module("organs.D_Immunity.organs.syntax_auditor")
        except ImportError:
            pass
        return

    # ── 1. nucleus.Z_Microkernel (top-level namespace) ─────────────────────
    if "nucleus.Z_Microkernel" not in sys.modules:
        pkg = types.ModuleType("nucleus.Z_Microkernel")
        pkg.__path__ = [str(_PROJECT_ROOT / "nucleus" / "Z_Microkernel")]
        pkg.__package__ = "nucleus.Z_Microkernel"
        sys.modules["nucleus.Z_Microkernel"] = pkg

    # ── 2. nucleus.Z_Microkernel.gateways namespace ─────────────────────────
    if "nucleus.Z_Microkernel.gateways" not in sys.modules:
        gw = types.ModuleType("nucleus.Z_Microkernel.gateways")
        gw.__path__ = [str(_PROJECT_ROOT / "nucleus" / "Z_Microkernel" / "gateways")]
        gw.__package__ = "nucleus.Z_Microkernel.gateways"
        gw.BaseMembrane = BaseMembrane
        sys.modules["nucleus.Z_Microkernel.gateways"] = gw

    # ── 2b. nucleus.Z_Microkernel.infrastructure namespace ───────────────────
    if "nucleus.Z_Microkernel.infrastructure" not in sys.modules:
        infra = types.ModuleType("nucleus.Z_Microkernel.infrastructure")
        infra.__path__ = [str(_PROJECT_ROOT / "nucleus" / "Z_Microkernel" / "infrastructure")]
        infra.__package__ = "nucleus.Z_Microkernel.infrastructure"
        sys.modules["nucleus.Z_Microkernel.infrastructure"] = infra

    # ── 3. nucleus.Z_Microkernel.gateways.base_membrane ────────────────────
    if "nucleus.Z_Microkernel.gateways.base_membrane" not in sys.modules:
        bm = types.ModuleType("nucleus.Z_Microkernel.gateways.base_membrane")
        bm.BaseMembrane = BaseMembrane
        sys.modules["nucleus.Z_Microkernel.gateways.base_membrane"] = bm

    # ── 4. nucleus.Z_Microkernel.organs.base_membrane ────────────────────────
    if "nucleus.Z_Microkernel.organs.base_membrane" not in sys.modules:
        organs_bm = types.ModuleType("nucleus.Z_Microkernel.organs.base_membrane")
        organs_bm.BaseMembrane = BaseMembrane
        sys.modules["nucleus.Z_Microkernel.organs.base_membrane"] = organs_bm

    # ── 5. nucleus.Z_Microkernel.organs namespace ────────────────────────────
    if "nucleus.Z_Microkernel.organs" not in sys.modules:
        organs = types.ModuleType("nucleus.Z_Microkernel.organs")
        organs.__path__ = [str(_PROJECT_ROOT / "nucleus" / "Z_Microkernel" / "organs")]
        organs.__package__ = "nucleus.Z_Microkernel.organs"
        organs.BaseMembrane = BaseMembrane
        sys.modules["nucleus.Z_Microkernel.organs"] = organs

    # ── 6. nucleus.Z_Microkernel.organs.paths ───────────────────────────────
    if "nucleus.Z_Microkernel.organs.paths" not in sys.modules:
        paths_mod = types.ModuleType("nucleus.Z_Microkernel.organs.paths")
        paths_mod.ProjectPaths = _ProjectPaths
        sys.modules["nucleus.Z_Microkernel.organs.paths"] = paths_mod

    # ── 7. nucleus.interfaces compatibility alias — prefer the canonical
    # Z-Spore package to avoid leaking the deprecated shim into test collection.
    if "nucleus.interfaces" not in sys.modules:
        _install_nucleus_interfaces_alias(_PROJECT_ROOT)

    # ── 8. Optional organs the managers try to lazy-import ──────────────────
    # SynapseRegistry — expose get_synapse_registry so other test suites
    # (e.g. D-Immunity) don't fail when this stub bleeds into their collection.
    if "nucleus.Z_Microkernel.organs.synapse_registry" not in sys.modules:
        sr_stub = types.ModuleType("nucleus.Z_Microkernel.organs.synapse_registry")
        sr_stub.get_synapse_registry = lambda: None  # type: ignore[attr-defined]
        sr_stub.SynapseRegistry = None  # type: ignore[attr-defined]
        sr_stub.SynapseRecord = None  # type: ignore[attr-defined]
        sr_stub.SynapseStatus = None  # type: ignore[attr-defined]
        sys.modules["nucleus.Z_Microkernel.organs.synapse_registry"] = sr_stub

    if "nucleus.Z_Microkernel.organs.metabolic_watchdog" not in sys.modules:
        # Import the real module so D-Immunity tests still work correctly.
        # Swarm managers use try/except for this optional dep, so they tolerate
        # the real module even if MetabolicWatchdog isn't fully initialised.
        try:
            importlib.import_module("nucleus.Z_Microkernel.organs.metabolic_watchdog")
        except ImportError:
            mw_stub = types.ModuleType("nucleus.Z_Microkernel.organs.metabolic_watchdog")
            sys.modules["nucleus.Z_Microkernel.organs.metabolic_watchdog"] = mw_stub

    # ── 9. Project root is already on sys.path above ─────────────────────────

    # ── 10. Pre-import syntax_auditor so cached in sys.modules before BOS_ROOT
    #        is changed by the bos_sandbox fixture (avoids lazy-import failures)
    try:
        importlib.import_module("organs.D_Immunity.organs.syntax_auditor")
    except ImportError:
        pass  # phagocyte_core handles BOS_ROOT pinning for first-time imports

def pytest_configure(config) -> None:  # noqa: ARG001
    _inject_stubs()
