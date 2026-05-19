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
# Conftest Wave3 ≡ Test
# 内涵 ≝ {Conftest, Wave3}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, ConftestWave3)}
# 功能 ⊢ {Conftest_Wave3, Init_Conftest, Validate_Wave3}
# =============================================================================

"""
Shared conftest helpers for Wave 3 integration tests.

Provides the BaseMembrane stub required to break circular import chains
when importing D-Execution / D-Gateway organs from the integration test suite.

Call ``inject_base_membrane_stub()`` explicitly from the tests that need this
bootstrap so importing the helper itself stays side-effect free.
"""


import atexit
import os
import shutil
import sys
import tempfile
import types
from pathlib import Path

from tests.integration.bootstrap import ensure_project_root_on_sys_path

_PROJECT_ROOT = Path(__file__).parents[2]  # tests/integration → project root
_WAVE3_RUNTIME_ROOT: Path | None = None


def ensure_wave3_runtime_root() -> Path:
    """Provision an isolated BOS_ROOT for Wave 3 tests when none is preconfigured."""
    configured_root = os.environ.get("BOS_ROOT")
    if configured_root:
        runtime_root = Path(configured_root).resolve()
        if runtime_root == _PROJECT_ROOT.resolve():
            configured_root = None
    if configured_root:
        runtime_root = Path(configured_root).resolve()
    else:
        global _WAVE3_RUNTIME_ROOT
        if _WAVE3_RUNTIME_ROOT is None:
            _WAVE3_RUNTIME_ROOT = Path(tempfile.mkdtemp(prefix="sharedbrain-wave3-"))
            atexit.register(shutil.rmtree, _WAVE3_RUNTIME_ROOT, ignore_errors=True)
        runtime_root = _WAVE3_RUNTIME_ROOT
        os.environ["BOS_ROOT"] = str(runtime_root)

    for directory in ("data", "logs", "run", "tmp"):
        (runtime_root / directory).mkdir(parents=True, exist_ok=True)

    return runtime_root


def inject_base_membrane_stub() -> None:
    """Pre-register a minimal BaseMembrane stub into sys.modules.

    Prevents the circular import:
        hatcher.py  →  nucleus.Z_Microkernel.gateways.base_membrane
            ↑                        ↓
        nucleus.Z_Microkernel.organs.__init__  (imports BaseMembrane)
    """
    runtime_root = ensure_wave3_runtime_root()

    class _BaseMembrane:
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

        def initialize(self) -> None:
            pass

        def shutdown(self) -> None:
            pass

        def call(self, action: str, params: dict | None = None) -> dict:
            handler = getattr(self, f"_handle_{action}", None)
            if handler is None:
                raise NotImplementedError(f"No handler for action '{action}'")
            return handler(params or {})

    class _ProjectPaths:
        _root: Path = runtime_root
        ROOT: Path = runtime_root

        @classmethod
        def get_root(cls) -> Path:
            return cls._root

        @classmethod
        def get_db_path(cls, organ_name: str = "", db_name: str = "main.db") -> Path:
            return cls._root / "data" / organ_name / db_name

        @classmethod
        def get_core_db_path(cls, db_name: str = "main.db") -> Path:
            return cls._root / "data" / db_name

        @classmethod
        def get_log_path(cls, log_type: str = "", log_name: str = "out.log") -> Path:
            return cls._root / "logs" / log_type / log_name

        @classmethod
        def get_config_path(cls, config_name: str = "", env: str | None = None) -> Path:
            return cls._root / "config" / config_name

        @classmethod
        def get_pid_path(cls, process_name: str = "") -> Path:
            return cls._root / "run" / f"{process_name}.pid"

        @classmethod
        def get_lock_path(cls, lock_name: str = "") -> Path:
            return cls._root / "run" / f"{lock_name}.lock"

        @classmethod
        def get_tmp_path(cls, tmp_name: str = "") -> Path:
            return cls._root / "tmp" / tmp_name

        @classmethod
        def reset(cls) -> None:
            """No-op reset for test stub compatibility with global conftest."""

    class _IOrgan:
        pass

    ensure_project_root_on_sys_path(_PROJECT_ROOT)

    def _ensure(name: str, factory, *, override: bool = False):
        if override or name not in sys.modules:
            sys.modules[name] = factory()

    _ensure(
        "nucleus.Z_Microkernel",
        lambda: _make_pkg(
            "nucleus.Z_Microkernel",
            str(_PROJECT_ROOT / "nucleus" / "Z_Microkernel"),
            BaseMembrane=_BaseMembrane,
        ),
        override=True,
    )
    _ensure(
        "nucleus.Z_Microkernel.gateways",
        lambda: _make_pkg(
            "nucleus.Z_Microkernel.gateways",
            str(_PROJECT_ROOT / "nucleus" / "Z_Microkernel" / "gateways"),
            BaseMembrane=_BaseMembrane,
        ),
        override=True,
    )
    _ensure(
        "nucleus.Z_Microkernel.gateways.base_membrane",
        lambda: _make_mod(
            "nucleus.Z_Microkernel.gateways.base_membrane",
            BaseMembrane=_BaseMembrane,
        ),
        override=True,
    )
    _ensure(
        "nucleus.Z_Microkernel.organs",
        lambda: _make_pkg(
            "nucleus.Z_Microkernel.organs",
            str(_PROJECT_ROOT / "nucleus" / "Z_Microkernel" / "organs"),
            BaseMembrane=_BaseMembrane,
        ),
        override=True,
    )
    _ensure(
        "nucleus.Z_Microkernel.organs.paths",
        lambda: _make_mod(
            "nucleus.Z_Microkernel.organs.paths",
            ProjectPaths=_ProjectPaths,
        ),
        override=True,
    )
    _ensure(
        "nucleus.interfaces",
        lambda: _make_pkg(
            "nucleus.interfaces",
            str(_PROJECT_ROOT / "nucleus" / "interfaces"),
            IOrgan=_IOrgan,
        ),
        override=True,
    )

    # SynapseRegistry stub
    if "nucleus.Z_Microkernel.organs.synapse_registry" not in sys.modules:
        sr_stub = types.ModuleType("nucleus.Z_Microkernel.organs.synapse_registry")
        sr_stub.get_synapse_registry = lambda: None  # type: ignore[attr-defined]
        sr_stub.SynapseRegistry = None  # type: ignore[attr-defined]
        sr_stub.SynapseRecord = None  # type: ignore[attr-defined]
        sr_stub.SynapseStatus = None  # type: ignore[attr-defined]
        sys.modules["nucleus.Z_Microkernel.organs.synapse_registry"] = sr_stub

    if "nucleus.Z_Microkernel.organs.metabolic_watchdog" not in sys.modules:
        try:
            import importlib

            importlib.import_module("nucleus.Z_Microkernel.organs.metabolic_watchdog")
        except Exception:  # noqa: BLE001
            mw_stub = types.ModuleType("nucleus.Z_Microkernel.organs.metabolic_watchdog")
            sys.modules["nucleus.Z_Microkernel.organs.metabolic_watchdog"] = mw_stub


def _make_pkg(name: str, path: str, **attrs) -> types.ModuleType:
    mod = types.ModuleType(name)
    mod.__path__ = [path]  # type: ignore[attr-defined]
    mod.__package__ = name
    for k, v in attrs.items():
        setattr(mod, k, v)
    return mod


def _make_mod(name: str, **attrs) -> types.ModuleType:
    mod = types.ModuleType(name)
    for k, v in attrs.items():
        setattr(mod, k, v)
    return mod
