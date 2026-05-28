"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Diagnostics ≡ Module
# 内涵 ≝ {Diagnostics}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Diagnostics)}
# 功能 ⊢ {Init_Diagnostics, Execute_Diagnostics, Validate_Diagnostics}
# =============================================================================



"""System diagnostics and health checks for SharedBrain B-OS."""


import importlib
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path


class CheckStatus(StrEnum):
    PASS = "pass"
    WARN = "warn"
    FAIL = "fail"
    SKIP = "skip"


@dataclass
class CheckResult:
    name: str
    status: CheckStatus
    message: str
    duration_ms: float = 0.0
    details: dict = field(default_factory=dict)
    fix_hint: str = ""


@dataclass
class DiagnosticsReport:
    timestamp: float
    results: list[CheckResult] = field(default_factory=list)

    @property
    def passed(self) -> int:
        return sum(1 for r in self.results if r.status == CheckStatus.PASS)

    @property
    def warned(self) -> int:
        return sum(1 for r in self.results if r.status == CheckStatus.WARN)

    @property
    def failed(self) -> int:
        return sum(1 for r in self.results if r.status == CheckStatus.FAIL)

    @property
    def overall_status(self) -> CheckStatus:
        if self.failed > 0:
            return CheckStatus.FAIL
        if self.warned > 0:
            return CheckStatus.WARN
        return CheckStatus.PASS

    def summary(self) -> str:
        status_icon = {"pass": "✅", "warn": "⚠️", "fail": "❌", "skip": "⏭️"}
        total = len(self.results)
        lines = [
            f"B-OS Doctor Report — {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(self.timestamp))}",
            f"Overall: {status_icon.get(self.overall_status.value, '?')} {self.overall_status.value.upper()}",
            f"Checks: {total} total — {self.passed} pass, {self.warned} warn, {self.failed} fail",
            "",
        ]
        for r in self.results:
            icon = status_icon.get(r.status.value, "?")
            lines.append(f"  {icon} {r.name:<40s} {r.message}")
            if r.fix_hint:
                lines.append(f"     → Fix: {r.fix_hint}")
        return "\n".join(lines)


CheckFn = Callable[[], CheckResult]


class SystemDoctor:
    """Runs diagnostic checks across all B-OS subsystems."""

    def __init__(self) -> None:
        self._checks: list[tuple[str, CheckFn]] = []
        self._register_defaults()

    def _register_defaults(self) -> None:
        self.register("python_version", self._check_python_version)
        self.register("config_dir", self._check_config_dir)
        self.register("data_dir", self._check_data_dir)
        self.register("roles_path", self._check_roles_path)
        self.register("plugin_interface", self._check_plugin_interface)
        self.register("tenant_interface", self._check_tenant_interface)
        self.register("rbac_interface", self._check_rbac_interface)
        self.register("trace_context", self._check_trace_context)
        self.register("slo_dashboard", self._check_slo_dashboard)
        self.register("federation_config", self._check_federation_config)
        self.register("plugin_registry", self._check_plugin_registry)
        self.register("node_identity", self._check_node_identity)
        self.register("rl_optimizer", self._check_rl_optimizer)
        # PRD-008: Gap-fill checks
        self.register("holo_memory", self._check_holo_memory)
        self.register("plugin_ecosystem", self._check_plugin_ecosystem)
        self.register("daemon_port_config", self._check_daemon_port_config)
        self.register("symphony_module", self._check_symphony_module)
        # UX-9.5: extended baseline checks
        self.register("fastapi_import", self._check_fastapi)
        self.register("sqlite3_import", self._check_sqlite3)
        self.register("logs_dir", self._check_logs_dir)
        self.register("disk_write", self._check_disk_write)

    def register(self, name: str, check_fn: CheckFn) -> None:
        self._checks.append((name, check_fn))

    def run(self) -> DiagnosticsReport:
        report = DiagnosticsReport(timestamp=time.time())
        for name, fn in self._checks:
            t0 = time.monotonic()
            try:
                result = fn()
                result.duration_ms = round((time.monotonic() - t0) * 1000, 2)
            except Exception as exc:  # noqa: BLE001 — calls user-registered check function; check implementations may raise any exception
                result = CheckResult(
                    name=name,
                    status=CheckStatus.FAIL,
                    message=f"Check raised exception: {exc}",
                    duration_ms=round((time.monotonic() - t0) * 1000, 2),
                    fix_hint="Investigate traceback — check raised unexpectedly",
                )
            report.results.append(result)
        return report

    # --- Built-in check methods ---

    def _check_python_version(self) -> CheckResult:
        major, minor = sys.version_info[:2]
        if major < 3 or (major == 3 and minor < 10):
            return CheckResult(
                "python_version",
                CheckStatus.FAIL,
                f"Python {major}.{minor} < 3.10",
                fix_hint="Upgrade to Python ≥ 3.10",
            )
        return CheckResult("python_version", CheckStatus.PASS, f"Python {major}.{minor}")

    def _check_config_dir(self) -> CheckResult:
        p = Path("config")
        if not p.exists():
            return CheckResult(
                "config_dir",
                CheckStatus.FAIL,
                "config/ directory missing",
                fix_hint="Run from repository root, or create config/ directory",
            )
        return CheckResult(
            "config_dir",
            CheckStatus.PASS,
            f"config/ present ({len(list(p.iterdir()))} files)",
        )

    def _check_data_dir(self) -> CheckResult:
        p = Path("data")
        if not p.exists():
            return CheckResult(
                "data_dir",
                CheckStatus.WARN,
                "data/ directory missing",
                fix_hint="Run `mkdir -p data/db/core` or start the daemon to auto-create",
            )
        return CheckResult("data_dir", CheckStatus.PASS, "data/ present")

    def _try_import(self, module: str, label: str, fix: str) -> CheckResult:
        try:
            importlib.import_module(module)
            return CheckResult(label, CheckStatus.PASS, f"{module} importable")
        except ImportError as e:
            return CheckResult(label, CheckStatus.FAIL, str(e), fix_hint=fix)

    def _check_plugin_interface(self) -> CheckResult:
        return self._try_import(
            "nucleus.Z_Spore.interfaces.plugin_interface",
            "plugin_interface",
            "Check nucleus/Z-Spore/interfaces/plugin_interface.py exists",
        )

    def _check_tenant_interface(self) -> CheckResult:
        return self._try_import(
            "nucleus.Z_Spore.interfaces.tenant",
            "tenant_interface",
            "Check nucleus/Z-Spore/interfaces/tenant.py exists",
        )

    def _check_rbac_interface(self) -> CheckResult:
        return self._try_import(
            "nucleus.Z_Spore.interfaces.rbac",
            "rbac_interface",
            "Check nucleus/Z-Spore/interfaces/rbac.py exists",
        )

    def _check_trace_context(self) -> CheckResult:
        return self._try_import(
            "nucleus.Z_Spore.interfaces.trace_context",
            "trace_context",
            "Check nucleus/Z-Spore/interfaces/trace_context.py exists",
        )

    def _check_slo_dashboard(self) -> CheckResult:
        return self._try_import(
            "organs.D_Monitoring.slo_dashboard",
            "slo_dashboard",
            "Check organs/D-Monitoring/slo_dashboard.py exists",
        )

    def _check_federation_config(self) -> CheckResult:
        p = Path("config/federation.yaml")
        if not p.exists():
            return CheckResult(
                "federation_config",
                CheckStatus.WARN,
                "config/federation.yaml missing",
                fix_hint="Copy config/federation.yaml.example or create with empty peers: []",
            )
        return CheckResult("federation_config", CheckStatus.PASS, "federation.yaml present")

    def _check_plugin_registry(self) -> CheckResult:
        p = Path("config/plugin_registry.yaml")
        if not p.exists():
            return CheckResult(
                "plugin_registry",
                CheckStatus.WARN,
                "config/plugin_registry.yaml missing",
                fix_hint="Create config/plugin_registry.yaml with plugins: [] entry",
            )
        return CheckResult("plugin_registry", CheckStatus.PASS, "plugin_registry.yaml present")

    def _check_node_identity(self) -> CheckResult:
        return self._try_import(
            "organs.D_Gateway.organs.node_identity",
            "node_identity",
            "Check organs/D-Gateway/organs/node_identity.py exists",
        )

    def _check_rl_optimizer(self) -> CheckResult:
        return self._try_import(
            "organs.D_Execution.organs.rl_optimizer",
            "rl_optimizer",
            "Check organs/D-Execution/organs/rl_optimizer.py exists",
        )

    # -------------------------------------------------------------------------
    # PRD-008: Gap-fill checks
    # -------------------------------------------------------------------------

    def _check_holo_memory(self) -> CheckResult:
        """Verify HoloMemoryAPI is importable (hot tier accessible)."""
        try:
            importlib.import_module("organs.D_Memory.organs.holo_memory_api")

            return CheckResult("holo_memory", CheckStatus.PASS, "HoloMemoryAPI importable")
        except ImportError as e:
            return CheckResult(
                "holo_memory",
                CheckStatus.WARN,
                str(e),
                fix_hint="Check organs/D-Memory/organs/holo_memory_api.py",
            )

    def _check_plugin_ecosystem(self) -> CheckResult:
        """Verify at least one plugin config exists in config/plugins/."""
        plugins_dir = Path("config/plugins")
        if not plugins_dir.exists():
            return CheckResult(
                "plugin_ecosystem",
                CheckStatus.WARN,
                "config/plugins/ missing",
                fix_hint="Create config/plugins/ with example plugins",
            )
        plugin_files = list(plugins_dir.rglob("*.yaml")) + list(plugins_dir.rglob("*.py"))
        count = len(plugin_files)
        if count == 0:
            return CheckResult(
                "plugin_ecosystem",
                CheckStatus.WARN,
                "No plugin files found in config/plugins/",
                fix_hint="Add .yaml or .py plugin definitions to config/plugins/",
            )
        return CheckResult(
            "plugin_ecosystem",
            CheckStatus.PASS,
            f"{count} plugin file(s) found in config/plugins/",
        )

    def _check_daemon_port_config(self) -> CheckResult:
        """Verify BOS_API_PORT is defined or defaults are sane."""
        import os

        port_str = os.environ.get("BOS_API_PORT", "7420")
        try:
            port = int(port_str)
        except ValueError:
            return CheckResult(
                "daemon_port_config",
                CheckStatus.FAIL,
                f"BOS_API_PORT='{port_str}' is not a valid integer",
                fix_hint="Set BOS_API_PORT to a valid port number (1024–65535)",
            )
        if port < 1024 or port > 65535:
            return CheckResult(
                "daemon_port_config",
                CheckStatus.FAIL,
                f"BOS_API_PORT={port} is outside valid range (1024–65535)",
                fix_hint="Set BOS_API_PORT to a valid port number",
            )
        return CheckResult(
            "daemon_port_config",
            CheckStatus.PASS,
            f"BOS_API_PORT={port} valid",
        )

    def _check_symphony_module(self) -> CheckResult:
        """Verify Symphony module is importable."""
        try:
            importlib.import_module("organs.D_Execution.organs.symphony")
            return CheckResult("symphony_module", CheckStatus.PASS, "symphony module importable")
        except ImportError as e:
            return CheckResult(
                "symphony_module",
                CheckStatus.WARN,
                str(e),
                fix_hint="Check organs/D-Execution/organs/symphony/ exists",
            )

    def _check_roles_path(self) -> CheckResult:
        """Verify config/roles/ exists and contains at least one role definition."""
        roles_dir = Path("config") / "roles"
        if not roles_dir.exists():
            return CheckResult(
                "roles_path",
                CheckStatus.FAIL,
                "config/roles/ directory missing",
                fix_hint="Roles were migrated from roles/ to config/roles/ in P9. "
                "Run from repository root or check P9 migration.",
            )
        role_files = list(roles_dir.glob("*.yaml")) + list(roles_dir.glob("*.md"))
        if not role_files:
            return CheckResult(
                "roles_path",
                CheckStatus.WARN,
                "config/roles/ is empty — no role definitions found",
                fix_hint="Add .yaml or .md role files to config/roles/",
            )
        return CheckResult(
            "roles_path",
            CheckStatus.PASS,
            f"config/roles/ present with {len(role_files)} role(s)",
        )

    def _check_fastapi(self) -> CheckResult:
        """Verify fastapi is importable (required for the daemon API)."""
        return self._try_import(
            "fastapi",
            "fastapi_import",
            "Install fastapi: pip install fastapi  (or: pip install -r requirements/core.txt)",
        )

    def _check_sqlite3(self) -> CheckResult:
        """Verify stdlib sqlite3 is available (required for all DB-backed organs)."""
        return self._try_import(
            "sqlite3",
            "sqlite3_import",
            "sqlite3 is a Python stdlib module — your Python installation may be incomplete",
        )

    def _check_logs_dir(self) -> CheckResult:
        """Verify analysis/analysis/logs/ directory exists (required for daemon and organ logging)."""
        p = Path("logs")
        if not p.exists():
            return CheckResult(
                "logs_dir",
                CheckStatus.WARN,
                "analysis/analysis/logs/ directory missing",
                fix_hint="Create it: mkdir -p logs  (the daemon creates it on first start)",
            )
        return CheckResult("logs_dir", CheckStatus.PASS, "analysis/analysis/logs/ present")

    def _check_disk_write(self) -> CheckResult:
        """Verify the working directory is writable (disk space / permissions check)."""
        import tempfile

        try:
            with tempfile.NamedTemporaryFile(dir=".", prefix=".bos_doctor_", delete=True):
                pass
            return CheckResult("disk_write", CheckStatus.PASS, "Working directory is writable")
        except OSError as e:
            return CheckResult(
                "disk_write",
                CheckStatus.FAIL,
                f"Cannot write to working directory: {e}",
                fix_hint="Check disk space (df -h .) and file permissions (ls -la .)",
            )


_doctor: SystemDoctor | None = None


def get_system_doctor() -> SystemDoctor:
    global _doctor  # noqa: PLW0603
    if _doctor is None:
        _doctor = SystemDoctor()
    return _doctor
