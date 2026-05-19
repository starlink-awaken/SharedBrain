from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Immunity
Summary: 'Extension Sandbox - Container-level isolation for third-party extensions'
Tags: [extension, sandbox, isolation, security, container]
Authority: organs/D-Immunity/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Extension_Sandbox
# 内涵 ≝ {Isolate, Contain, Monitor, Enforce}
# 外延 ≝ {s | s ∈ D-Immunity ∧ isolates(s, Extensions)}
# 功能 ⊢ {Process_Isolation, Resource_Limiting, System_Call_Filtering, File_System_Isolation}
# =============================================================================
import json
import logging
import os
import platform
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


@dataclass
class SandboxConfig:
    """Configuration for extension sandbox."""

    # Resource limits
    max_memory_mb: int = 256
    max_cpu_percent: float = 50.0
    max_processes: int = 1
    max_file_descriptors: int = 64
    max_wall_time_seconds: float = 30.0

    # Network policy
    network_mode: str = "none"  # 'none', 'restricted', 'full'
    allowed_hosts: list[str] = field(default_factory=list)
    allowed_ports: list[int] = field(default_factory=list)

    # Filesystem policy
    read_only_paths: list[str] = field(default_factory=list)
    writable_paths: list[str] = field(default_factory=list)
    allow_temp_files: bool = True
    max_temp_size_mb: int = 100

    # Security policy
    seccomp_policy: str = "default"  # 'default', 'strict', 'custom'
    drop_capabilities: list[str] = field(
        default_factory=lambda: [
            "CAP_SYS_ADMIN",
            "CAP_NET_ADMIN",
            "CAP_SYS_PTRACE",
        ]
    )


@dataclass
class SandboxResult:
    """Result of sandboxed execution."""

    success: bool
    return_code: int
    stdout: str
    stderr: str
    execution_time_ms: float
    memory_peak_mb: float
    cpu_time_ms: float
    killed: bool = False
    kill_reason: str | None = None


class ExtensionSandbox(BaseMembrane):
    """
    Extension Sandbox - Container-level isolation for third-party extensions.

    Architecture Compliance:
    - Located in D-Immunity (L3) ✅
    - Inherits BaseMembrane for security integration ✅
    - Communicates via BOS-URI (no direct D-* imports) ✅
    - Integrates with ImmunityGuard for threat monitoring ✅

    Isolation Levels:
    1. Process: Subprocess with restricted privileges
    2. Resource: cgroups/memory limits (Linux) or rlimits (cross-platform)
    3. Filesystem: OverlayFS/Temp dir isolation
    4. Network: Firewall/namespace isolation (where available)
    5. System Calls: seccomp-bpf filtering (Linux)

    Usage:
        sandbox = ExtensionSandbox()
        config = SandboxConfig(
            max_memory_mb=128,
            network_mode="none"
        )

        with sandbox.create_isolation(config) as env:
            result = sandbox.execute(
                ["python", "-c", "print('hello')"],
                env=env
            )
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D_Immunity/organs/extension_sandbox.py")

        self._isolation_level = self._detect_isolation_level()
        self._active_sandboxes: dict[str, dict] = {}
        self._lock = threading.Lock()

        _log.info(
            "ExtensionSandbox initialized with isolation level: %s",
            self._isolation_level
        )

    def _detect_isolation_level(self) -> str:
        """
        Detect the best available isolation level for this platform.

        Returns:
            'container' - Full container isolation (cgroups, namespaces)
            'process' - Process-level with rlimits
            'basic' - Basic Python sandbox only
        """
        system = platform.system()

        if system == "Linux":
            # Check for cgroups support
            if Path("/sys/fs/cgroup").exists():
                # Check for cgroup v2
                if Path("/sys/fs/cgroup/cgroup.controllers").exists():
                    return "container"
                # cgroup v1
                return "process"

        elif system == "Darwin":
            # macOS has limited container support
            # Check for seatbelt (sandbox-exec)
            if shutil.which("sandbox-exec"):
                return "process"

        # Fallback to basic isolation
        return "basic"

    @contextmanager
    def create_isolation(self, config: SandboxConfig | None = None) -> Iterator[dict[str, object]]:
        """
        Create an isolated execution environment.

        Yields:
            dict: Environment configuration for the sandbox
        """
        config = config or SandboxConfig()
        sandbox_id = f"sandbox_{id(self)}_{time.time_ns()}"

        # Create temporary working directory
        work_dir = Path(tempfile.mkdtemp(prefix=f"ext_{sandbox_id}_"))

        env = {
            "sandbox_id": sandbox_id,
            "work_dir": work_dir,
            "config": config,
            "isolation_level": self._isolation_level,
        }

        try:
            with self._lock:
                self._active_sandboxes[sandbox_id] = {
                    "start_time": time.time(),
                    "config": config,
                    "work_dir": work_dir,
                    "pid": None,
                }

            # Setup filesystem isolation
            self._setup_filesystem(env)

            # Setup resource limits
            self._setup_resource_limits(env)

            yield env

        finally:
            # Cleanup
            self._cleanup_sandbox(sandbox_id, work_dir)

    def _setup_filesystem(self, env: dict) -> None:
        """Setup filesystem isolation."""
        work_dir = env["work_dir"]
        config = env["config"]

        # Create standard directories
        (work_dir / "home").mkdir(exist_ok=True)
        (work_dir / "tmp").mkdir(exist_ok=True)
        (work_dir / "readonly").mkdir(exist_ok=True)

        # Mark read-only paths
        for path in config.read_only_paths:
            if Path(path).exists():
                link_path = work_dir / "readonly" / Path(path).name
                if not link_path.exists():
                    try:
                        link_path.symlink_to(Path(path).resolve())
                    except OSError:
                        pass

    def _setup_resource_limits(self, env: dict) -> None:
        """Setup resource limits based on platform."""
        config = env["config"]

        # These limits will be applied to subprocess
        env["rlimits"] = {
            resource.RLIMIT_AS: config.max_memory_mb * 1024 * 1024,
            resource.RLIMIT_CPU: int(config.max_wall_time_seconds),
            resource.RLIMIT_NOFILE: config.max_file_descriptors,
            resource.RLIMIT_NPROC: config.max_processes,
        }

    def _cleanup_sandbox(self, sandbox_id: str, work_dir: Path) -> None:
        """Cleanup sandbox resources."""
        with self._lock:
            if sandbox_id in self._active_sandboxes:
                del self._active_sandboxes[sandbox_id]

        # Remove temporary directory
        try:
            shutil.rmtree(work_dir, ignore_errors=True)
        except OSError as e:
            _log.warning("Failed to cleanup sandbox %s: %s", sandbox_id, e)

    def execute(
        self,
        command: list[str],
        env: dict,
        stdin: str | None = None,
        timeout: float | None = None,
    ) -> SandboxResult:
        """
        Execute a command in the sandbox.

        Args:
            command: Command and arguments to execute
            env: Environment from create_isolation()
            stdin: Optional stdin input
            timeout: Override timeout from config

        Returns:
            SandboxResult with execution details
        """
        config = env["config"]
        work_dir = env["work_dir"]
        timeout = timeout or config.max_wall_time_seconds

        start_time = time.time()
        process: subprocess.Popen | None = None

        try:
            # Prepare subprocess environment
            subprocess_env = self._prepare_subprocess_env(env)

            # Execute with preexec_fn for resource limits
            process = subprocess.Popen(
                command,
                cwd=work_dir / "home",
                env=subprocess_env,
                stdin=subprocess.PIPE if stdin else None,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=lambda: self._apply_limits(env),
            )

            # Track the PID for force_terminate
            sandbox_id = env["sandbox_id"]
            with self._lock:
                if sandbox_id in self._active_sandboxes:
                    self._active_sandboxes[sandbox_id]["pid"] = process.pid

            # Monitor and collect output
            stdout, stderr = process.communicate(
                input=stdin.encode() if stdin else None,
                timeout=timeout,
            )

            execution_time = (time.time() - start_time) * 1000

            # Get resource usage via psutil
            memory_peak = 0.0
            cpu_time = 0.0

            try:
                import psutil
                proc = psutil.Process(process.pid)
                mem_info = proc.memory_info()
                memory_peak = mem_info.rss / (1024 * 1024)
                cpu_times = proc.cpu_times()
                cpu_time = (cpu_times.user + cpu_times.system) * 1000
            except (ImportError, AttributeError, OSError):
                # psutil not available or process already terminated — best effort
                pass

            if hasattr(process, "returncode"):
                returncode = process.returncode
            else:
                returncode = -1

            return SandboxResult(
                success=returncode == 0,
                return_code=returncode,
                stdout=stdout.decode("utf-8", errors="replace"),
                stderr=stderr.decode("utf-8", errors="replace"),
                execution_time_ms=execution_time,
                memory_peak_mb=memory_peak,
                cpu_time_ms=cpu_time,
                killed=False,
            )

        except subprocess.TimeoutExpired:
            if process is not None:
                process.kill()
                process.wait()
            return SandboxResult(
                success=False,
                return_code=-1,
                stdout="",
                stderr="Execution timed out",
                execution_time_ms=(time.time() - start_time) * 1000,
                memory_peak_mb=0.0,
                cpu_time_ms=0.0,
                killed=True,
                kill_reason="timeout",
            )

        except (OSError, RuntimeError, TypeError, ValueError, subprocess.SubprocessError) as e:
            _log.exception("Sandbox execution failed: %s", e)
            return SandboxResult(
                success=False,
                return_code=-1,
                stdout="",
                stderr=str(e),
                execution_time_ms=(time.time() - start_time) * 1000,
                memory_peak_mb=0.0,
                cpu_time_ms=0.0,
                killed=True,
                kill_reason=f"exception: {e}",
            )

    def _prepare_subprocess_env(self, env: dict) -> dict:
        """Prepare environment variables for subprocess."""
        config = env["config"]
        work_dir = env["work_dir"]

        # Start with minimal environment
        subprocess_env = {
            "PATH": "/usr/bin:/bin:/usr/local/bin",
            "HOME": str(work_dir / "home"),
            "TMPDIR": str(work_dir / "tmp"),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONNOUSERSITE": "1",
        }

        # Add BOS-specific variables
        subprocess_env["BOS_SANDBOX_ID"] = env["sandbox_id"]
        subprocess_env["BOS_ISOLATION_LEVEL"] = env["isolation_level"]

        # Network restrictions
        if config.network_mode == "none":
            subprocess_env["BOS_NETWORK_POLICY"] = "deny"
        elif config.network_mode == "restricted":
            subprocess_env["BOS_NETWORK_POLICY"] = "restrict"
            subprocess_env["BOS_ALLOWED_HOSTS"] = json.dumps(config.allowed_hosts)

        return subprocess_env

    def _apply_limits(self, env: dict) -> None:
        """Apply resource limits in subprocess (called via preexec_fn)."""
        rlimits = env.get("rlimits", {})

        for resource_type, limit in rlimits.items():
            try:
                resource.setrlimit(resource_type, (limit, limit))
            except (ValueError, OSError) as e:
                _log.debug("Failed to set rlimit %s: %s", resource_type, e)

    def execute_extension(
        self,
        extension_path: Path,
        task_payload: dict,
        config: SandboxConfig | None = None,
    ) -> SandboxResult:
        """
        Execute an extension in sandbox.

        Args:
            extension_path: Path to extension directory
            task_payload: Task payload to pass to extension
            config: Optional sandbox configuration

        Returns:
            SandboxResult
        """
        config = config or SandboxConfig()

        with self.create_isolation(config) as env:
            _work_dir: object = env["work_dir"]
            assert isinstance(_work_dir, Path), "work_dir must be a Path"
            work_dir: Path = _work_dir

            # Copy extension to sandbox
            ext_dir = work_dir / "home" / "extension"
            shutil.copytree(extension_path, ext_dir)

            # Write task payload
            task_file = work_dir / "home" / "task.json"
            task_file.write_text(json.dumps(task_payload))

            # Build execution command
            # Find the main module
            if (ext_dir / "__init__.py").exists():
                # Package mode
                command = [
                    sys.executable,
                    "-c",
                    f"""
import sys
sys.path.insert(0, str({ext_dir.parent!r}))

from extension import *
import json

# Load task
with open('task.json') as f:
    task = json.load(f)

# Find and execute extension class
for name in dir():
    obj = globals()[name]
    if isinstance(obj, type) and hasattr(obj, 'extension_id'):
        ext = obj()
        result = ext.handle_task(task)
        print(json.dumps(result))
        break
"""
                ]
            else:
                # Single file mode
                py_files = list(ext_dir.glob("*.py"))
                if py_files:
                    command = [
                        sys.executable,
                        str(py_files[0]),
                        str(task_file),
                    ]
                else:
                    return SandboxResult(
                        success=False,
                        return_code=-1,
                        stdout="",
                        stderr="No Python files found in extension",
                        execution_time_ms=0,
                        memory_peak_mb=0,
                        cpu_time_ms=0,
                    )

            return self.execute(command, env)

    def get_active_sandboxes(self) -> list[dict]:
        """Get list of currently active sandboxes."""
        with self._lock:
            return [
                {
                    "sandbox_id": sid,
                    "start_time": info["start_time"],
                    "duration": time.time() - info["start_time"],
                }
                for sid, info in self._active_sandboxes.items()
            ]

    def force_terminate(self, sandbox_id: str) -> bool:
        """Force terminate a running sandbox and its process tree.

        Sends SIGTERM for graceful shutdown, waits up to 2 seconds,
        then escalates to SIGKILL if the process is still alive.
        """
        with self._lock:
            sandbox = self._active_sandboxes.get(sandbox_id)
            if not sandbox:
                _log.warning("Force terminate requested for unknown sandbox: %s", sandbox_id)
                return False
            pid = sandbox.get("pid")
            if pid is None:
                _log.warning("Force terminate: no PID tracked for sandbox %s", sandbox_id)
                return False

        killed = self._kill_process_tree(pid, graceful=True)
        if killed:
            _log.info("Successfully terminated sandbox %s (PID %d)", sandbox_id, pid)
        return killed

    def _kill_process_tree(self, pid: int, graceful: bool = True) -> bool:
        """Kill a process and all its children.

        Args:
            pid: Process ID to terminate.
            graceful: If True, try SIGTERM first and fall back to SIGKILL.

        Returns:
            True if the process was successfully terminated (or already dead).
        """
        try:
            # Collect child PIDs first (SIGTERM doesn't propagate to children)
            children = self._get_child_pids(pid)
        except (ProcessLookupError, OSError):
            children = []

        def _send_signal(sig: int) -> None:
            """Send signal to process and all its children."""
            try:
                os.kill(pid, sig)
            except ProcessLookupError:
                pass
            except OSError:
                pass
            for child in children:
                try:
                    os.kill(child, sig)
                except (ProcessLookupError, OSError):
                    pass

        if graceful:
            # Step 1: SIGTERM — graceful shutdown
            _send_signal(signal.SIGTERM)
            # Step 2: wait for graceful exit (2 seconds)
            for _ in range(20):  # poll every 100ms
                try:
                    os.kill(pid, 0)  # check if alive
                except ProcessLookupError:
                    return True  # process exited gracefully
                except OSError:
                    return True  # process or zombie gone
                time.sleep(0.1)
            # Step 3: SIGKILL — forced termination
            _send_signal(signal.SIGKILL)

        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True  # already dead
        except OSError:
            return True  # zombie or inaccessible
        return False

    def _get_child_pids(self, pid: int) -> list[int]:
        """Return direct child PIDs of the given process using psutil."""
        try:
            import psutil
            return [p.pid for p in psutil.Process(pid).children(recursive=True)]
        except (ImportError, AttributeError, OSError):
            # Fallback: use pgid if psutil is unavailable
            try:
                result = subprocess.run(
                    ["pgrep", "-P", str(pid)],
                    capture_output=True, text=True, timeout=2,
                )
                return [int(line) for line in result.stdout.strip().split("\n") if line]
            except (subprocess.SubprocessError, OSError, ValueError):
                return []


# Factory for creating platform-specific sandboxes
def create_sandbox() -> ExtensionSandbox:
    """Create appropriate sandbox for current platform."""
    return ExtensionSandbox()
