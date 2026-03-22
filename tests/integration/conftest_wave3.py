"""
Shared conftest helpers for Wave 3 integration tests.

Provides the BaseMembrane stub required to break circular import chains
when importing D-Execution / D-Gateway organs from the integration test suite.

Automatically applied because this file is named conftest_wave3.py and
imported explicitly by both test modules.
"""

from __future__ import annotations

import os
import sys
import types
from pathlib import Path

from tests.integration.bootstrap import ensure_project_root_on_sys_path

_PROJECT_ROOT = Path(__file__).parents[2]  # tests/integration → project root


def inject_base_membrane_stub() -> None:
    """Pre-register a minimal BaseMembrane stub into sys.modules.

    Prevents the circular import:
        hatcher.py  →  nucleus.Z_Microkernel.gateways.base_membrane
            ↑                        ↓
        nucleus.Z_Microkernel.organs.__init__  (imports BaseMembrane)
    """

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
        _root: Path = Path(os.environ.get("BOS_ROOT", str(_PROJECT_ROOT)))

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

    def _ensure(name: str, factory):
        if name not in sys.modules:
            sys.modules[name] = factory()

    _ensure(
        "nucleus.Z_Microkernel",
        lambda: _make_pkg(
            "nucleus.Z_Microkernel",
            str(_PROJECT_ROOT / "nucleus" / "Z_Microkernel"),
            BaseMembrane=_BaseMembrane,
        ),
    )
    _ensure(
        "nucleus.Z_Microkernel.gateways",
        lambda: _make_pkg(
            "nucleus.Z_Microkernel.gateways",
            str(_PROJECT_ROOT / "nucleus" / "Z_Microkernel" / "gateways"),
            BaseMembrane=_BaseMembrane,
        ),
    )
    _ensure(
        "nucleus.Z_Microkernel.gateways.base_membrane",
        lambda: _make_mod(
            "nucleus.Z_Microkernel.gateways.base_membrane",
            BaseMembrane=_BaseMembrane,
        ),
    )
    _ensure(
        "nucleus.Z_Microkernel.organs",
        lambda: _make_pkg(
            "nucleus.Z_Microkernel.organs",
            str(_PROJECT_ROOT / "nucleus" / "Z_Microkernel" / "organs"),
            BaseMembrane=_BaseMembrane,
        ),
    )
    _ensure(
        "nucleus.Z_Microkernel.organs.paths",
        lambda: _make_mod(
            "nucleus.Z_Microkernel.organs.paths",
            ProjectPaths=_ProjectPaths,
        ),
    )
    _ensure(
        "nucleus.interfaces",
        lambda: _make_pkg(
            "nucleus.interfaces",
            str(_PROJECT_ROOT / "nucleus" / "interfaces"),
            IOrgan=_IOrgan,
        ),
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


# Apply on import
inject_base_membrane_stub()
