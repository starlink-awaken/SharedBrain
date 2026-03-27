# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.3.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: L3
Constraint: "[!!] SYSTEM_BASE_SANDBOXED_WITH_METABOLIC_TAX"
---
"""
# 🧱 B-OS 基础细胞膜协议 (Base Membrane Protocol v1.3.0)
# 目的: 提供物理沙盒拦截、基于威胁等级的访问控制、以及强制性能量代谢（EU 计费）。

from __future__ import annotations

import importlib
import logging
import os
import sqlite3
import sys
import threading
import time
import uuid
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

_MODULE_ALIASES = (
    "nucleus.Z_Spore.init.base_membrane",
    "nucleus.Z_Microkernel.organs.base_membrane",
    "nucleus.Z_Microkernel.gateways.base_membrane",
)
_current_module = sys.modules.get(__name__)
if _current_module is not None:
    for _alias in _MODULE_ALIASES:
        sys.modules[_alias] = _current_module

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Spore.init.organ_protocol import IOrgan
from nucleus.Z_Spore.init.trace_context import _TRACE_CONTEXT

_log = logging.getLogger(__name__)


# ── Economy coordinator — single boundary-crossing point (ARCH-02) ──────────────
def _load_coordinator_class():
    """Lazy-load Coordinator from D-Execution (single crossing point — ARCH-02 compliant).

    Only this function contains the upward import; all call-sites use this helper.
    Returns None when D-Execution is unavailable.
    """
    try:
        module = importlib.import_module("organs.D_Execution.organs.execution_coordinator")
        return module.Coordinator
    except ImportError:
        return None


# ──────────────────────────────────────────────────────────────────────────────────

# 导入读写锁
try:
    from ..infrastructure.storage.persistence_provider import PersistenceProvider
    from ..utilities.rwlock import RWLock
except ImportError:
    # 测试环境的回退：使用普通互斥锁
    import threading
    from contextlib import AbstractContextManager as ContextManager

    # 模拟 PersistenceProvider
    class PersistenceProvider:
        @staticmethod
        def get_connection(db_path, timeout=5.0):
            conn = sqlite3.connect(db_path, timeout=timeout)
            conn.execute("PRAGMA journal_mode=WAL")
            return conn

    class RWLock:  # type: ignore[misc]
        """简化的读写锁回退实现（使用互斥锁）"""

        def __init__(self):
            self._lock = threading.Lock()

        def acquire_read(self) -> None:
            self._lock.acquire()

        def release_read(self) -> None:
            self._lock.release()

        def acquire_write(self) -> None:
            self._lock.acquire()

        def release_write(self) -> None:
            self._lock.release()

        def read_lock(self) -> ContextManager:
            return _LockContext(self._lock)

        def write_lock(self) -> ContextManager:
            return _LockContext(self._lock)

    class _LockContext:
        """锁上下文管理器"""

        def __init__(self, lock: threading.Lock):
            self._lock = lock

        def __enter__(self):
            self._lock.acquire()
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            self._lock.release()
            return False


# --- [TSK-404] 智力审计沙盒 (Capability-Aware Sandbox) ---
_sandbox_active = False


class _AuditCacheManager:
    """基于哈希的审计结果缓存，减少重复校验开销"""

    _cache: dict[str, bool] = {}
    _lock = threading.Lock()

    @classmethod
    def check(cls, key: str) -> bool | None:
        with cls._lock:
            return cls._cache.get(key)

    @classmethod
    def update(cls, key: str, result: bool):
        with cls._lock:
            if len(cls._cache) > 1000:  # LRU 简易版：容量限制
                cls._cache.clear()
            cls._cache[key] = result


class _SandboxManager:
    """线程安全的引用计数沙盒管理器（使用读写锁优化）"""

    _rwlock = RWLock()  # 使用读写锁替代互斥锁
    _active = False
    _ref_count = 0
    _last_active = 0.0  # 最后激活时间戳
    _activate_count = 0  # 总激活次数
    _deactivate_count = 0  # 总停用次数

    @classmethod
    def activate(cls) -> None:
        """激活沙盒（写操作）"""
        with cls._rwlock.write_lock():
            cls._ref_count += 1
            cls._active = True
            cls._last_active = time.time()
            cls._activate_count += 1

    @classmethod
    def is_active(cls) -> bool:
        """检查沙盒是否激活（读操作）"""
        with cls._rwlock.read_lock():
            return cls._active

    @classmethod
    def deactivate(cls) -> None:
        """停用沙盒（写操作）"""
        with cls._rwlock.write_lock():
            if cls._ref_count > 0:
                cls._ref_count -= 1
                if cls._ref_count == 0:
                    cls._active = False
                    cls._deactivate_count += 1

    @classmethod
    def get_ref_count(cls) -> int:
        """获取引用计数（读操作）"""
        with cls._rwlock.read_lock():
            return cls._ref_count

    @classmethod
    def get_stats(cls) -> dict:
        """获取沙盒统计信息（读操作）"""
        with cls._rwlock.read_lock():
            return {
                "active": cls._active,
                "ref_count": cls._ref_count,
                "last_active": cls._last_active,
                "activate_count": cls._activate_count,
                "deactivate_count": cls._deactivate_count,
                "idle_time": time.time() - cls._last_active if not cls._active else 0,
            }


def _report_threat(event_type: str, source: str, detail: str, level: int = 1) -> None:
    """物理记录安全威胁"""
    db_path = os.path.join(
        os.environ.get("BOS_ROOT", "."), str(ProjectPaths.get_db_path("immunity", "threats.db"))
    )
    try:
        from nucleus.Z_Microkernel.infrastructure.storage.sqlite_provider import (
            SQLiteRelationalPlugin,
        )

        db = SQLiteRelationalPlugin(db_path)
        db.connect()
        db.execute(
            "CREATE TABLE IF NOT EXISTS security_events (event_type TEXT, source_node TEXT, detail TEXT, threat_level INTEGER)"
        )
        db.execute(
            "INSERT INTO security_events (event_type, source_node, detail, threat_level) VALUES (?, ?, ?, ?)",
            (event_type, source, detail, level),
        )
        db.disconnect()
    except OSError as e:  # DEBT-011-fix: Specific exception type for DB operations
        _log.warning("⚠️ [BaseMembrane] Security event DB error: %s", e)


def membrane_audit_hook(event: str, args: tuple[Any, ...]) -> None:
    if not _sandbox_active:
        return

    # 物理拦截逻辑
    if event in ("subprocess.Popen", "os.system", "os.exec", "os.posix_spawn"):
        # 尝试从缓存获取
        import hashlib

        cache_key = hashlib.md5(f"{event}:{args}".encode()).hexdigest()
        cached_res = _AuditCacheManager.check(cache_key)
        if cached_res is True:
            return

        is_authorized = False
        import traceback

        stack = traceback.extract_stack()
        for frame in stack:
            f_path = frame.filename
            if "Z-Microkernel" in f_path or "D-Execution" in f_path or "Z-Spore" in f_path:
                is_authorized = True
                break

        if not is_authorized:
            detail = f"Blocked {event} with args {args}"
            _log.info(f"🛑 [Membrane Sandbox] 非法调用拦截: {detail}")
            _report_threat(
                "UNAUTHORIZED_SYSCALL", os.environ.get("BOS_AGENT_ID", "UNKNOWN"), detail, level=3
            )
            raise PermissionError(f"Unauthorized execution of {event}. Incident reported.")

        # 更新缓存
        _AuditCacheManager.update(cache_key, is_authorized)


if not hasattr(sys, "_membrane_hook_installed"):
    try:
        sys.addaudithook(membrane_audit_hook)
        sys._membrane_hook_installed = True  # type: ignore[attr-defined]
    except RuntimeError:  # DEBT-011-fix: sys.addaudithook raises RuntimeError when hooks are frozen
        pass

# Membrane 验证系统导入
# TYPE_CHECKING block for type annotations only (avoids circular import at runtime)
if TYPE_CHECKING:
    from nucleus.Z_Spore.membrane.audit_logger import AuditLogger
    from nucleus.Z_Spore.membrane.exceptions import MembraneViolationError
    from nucleus.Z_Spore.membrane.membrane_validator import MembraneValidator, Operation
    from nucleus.Z_Spore.membrane.trigger_engine import HookPhase, TriggerEngine

try:
    from nucleus.Z_Spore.membrane.audit_logger import AuditLogger
    from nucleus.Z_Spore.membrane.exceptions import MembraneViolationError
    from nucleus.Z_Spore.membrane.membrane_validator import MembraneValidator, Operation
    from nucleus.Z_Spore.membrane.trigger_engine import HookPhase, TriggerEngine

    _MEMBRANE_VALIDATION_ENABLED = True
except ImportError:
    _MEMBRANE_VALIDATION_ENABLED = False
    MembraneValidator = None  # type: ignore
    TriggerEngine = None  # type: ignore
    HookPhase = None  # type: ignore
    AuditLogger = None  # type: ignore
    MembraneViolationError = PermissionError  # type: ignore
    Operation = None  # type: ignore


# Runtime behavior hook registry (injectable by D-Immunity)
_MEMBRANE_RUNTIME_HOOK: Callable[[str, str, str], None] | None = None


def register_membrane_runtime_hook(hook: Callable[[str, str, str], None]) -> None:
    """Register a lightweight per-call hook. Called by D-Immunity RuntimeCallTracker."""
    global _MEMBRANE_RUNTIME_HOOK
    _MEMBRANE_RUNTIME_HOOK = hook


# ── Mixin imports (decomposed from god-class — see ADR-010 refactor) ──────────
from nucleus.Z_Spore.init.lifecycle_mixin import LifecycleMixin  # noqa: E402
from nucleus.Z_Spore.init.metadata_mixin import MetadataLoaderMixin  # noqa: E402
from nucleus.Z_Spore.init.registry_mixin import RegistryClientMixin  # noqa: E402

# ──────────────────────────────────────────────────────────────────────────────


class BaseMembrane(LifecycleMixin, MetadataLoaderMixin, RegistryClientMixin, IOrgan):
    """Thin composition base — all organ logic lives in mixins.

    所有 B-OS 器官的基础膜层。
    实现 IOrgan 接口，提供生命周期管理、安全沙盒和能量计量。

    责任分配 (decomposed per ADR-010 refactor):
    - LifecycleMixin        → initialize() / shutdown() / _discover_security_gateway()
    - MetadataLoaderMixin   → _load_metadata() / _parse_frontmatter()
    - RegistryClientMixin   → _register_with_coordinator()
    - BaseMembrane (here)   → membrane validation, metabolic tax, constraint checking

    增强功能 (O7 Membrane 运行时验证):
    1. 集成 MembraneValidator 进行运行时验证
    2. 集成 TriggerEngine 处理触发器
    3. 完整的审计日志记录
    4. 不可旁路的验证器设计
    """

    # 全局验证器和引擎（单例模式）
    _validator: MembraneValidator | None = None
    _trigger_engine: TriggerEngine | None = None
    _audit_logger: AuditLogger | None = None
    _membrane_system_initialized = False

    _audit_hook_installed = False

    @classmethod
    def initialize_membrane_system(
        cls,
        validator: MembraneValidator = None,
        trigger_engine: TriggerEngine = None,
        audit_logger: AuditLogger = None,
        spec_paths: list[str] = None,
    ) -> None:
        """
        初始化膜系统（应用启动时调用）

        Args:
            validator: MembraneValidator 实例（可选，创建新的如果未提供）
            trigger_engine: TriggerEngine 实例（可选，创建新的如果未提供）
            audit_logger: AuditLogger 实例（可选，创建新的如果未提供）
            spec_paths: 膜规范 YAML 文件路径列表
        """
        if not _MEMBRANE_VALIDATION_ENABLED:
            _log.info("⚠️ [BaseMembrane] Membrane validation not enabled, using fallback")
            return

        if validator is None:
            validator = MembraneValidator()

        if trigger_engine is None:
            trigger_engine = TriggerEngine(validator)

        if audit_logger is None:
            audit_logger = AuditLogger(enable_persistence=False)

        # 加载膜规范
        if spec_paths:
            for spec_path in spec_paths:
                try:
                    validator.load_membrane_spec(spec_path)
                    audit_logger.log_spec_loaded(
                        spec_name=validator.get_spec(
                            spec_path.split("/")[-1].replace(".yaml", "")
                        ).name,
                        spec_version=validator.get_spec(
                            spec_path.split("/")[-1].replace(".yaml", "")
                        ).version,
                        spec_path=spec_path,
                    )
                except (
                    ImportError,
                    OSError,
                    ValueError,
                ) as e:  # DEBT-011-fix: Specific exception types
                    _log.warning("⚠️ [BaseMembrane] Failed to load spec %s: %s", spec_path, e)

        cls._validator = validator
        cls._trigger_engine = trigger_engine
        cls._audit_logger = audit_logger
        cls._membrane_system_initialized = True

        _log.info(
            f"✅ [BaseMembrane] Membrane system initialized with {len(spec_paths or [])} specs"
        )

    @classmethod
    def get_validator(cls) -> MembraneValidator | None:
        """获取全局验证器"""
        return cls._validator

    @classmethod
    def get_trigger_engine(cls) -> TriggerEngine | None:
        """获取全局触发器引擎"""
        return cls._trigger_engine

    @classmethod
    def get_audit_logger(cls) -> AuditLogger | None:
        """获取全局审计日志器"""
        return cls._audit_logger

    @classmethod
    def is_membrane_system_initialized(cls) -> bool:
        """检查膜系统是否已初始化"""
        return cls._membrane_system_initialized

    def __init__(self, metadata_path: str = "unknown"):
        self.metadata_path = metadata_path
        self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
        self.organ_id = str(uuid.uuid4())
        self.status = "INITIALIZING"

        # 能量计量
        self.energy_consumed = 0.0

        # 安全引用 (延迟加载以避免循环依赖)
        self._security_gateway = None

        # 自动创建数据目录 (Persistence Standardization)
        self._ensure_data_directory()

        # 注册实例到 InstanceRegistry (TRK-027)
        try:
            from nucleus.Z_Microkernel.infrastructure.instance_registry import get_instance_registry
            get_instance_registry().register(self)
        except (ImportError, AttributeError):
            pass

    def _ensure_data_directory(self) -> None:
        """确保器官的 data/ 目录存在（标准路径：data/db/organs/D-Domain/）

        使用 PathResolver 获取标准化的数据目录路径，确保所有器官
        数据统一收敛到 data/db/organs/ 目录下。

        忽略不符合规范的路径，避免创建错误的目录结构。
        """
        if self.metadata_path == "unknown" or "organs/" not in self.metadata_path:
            return

        try:
            # 解析域名（如 D-Execution -> execution）
            parts = self.metadata_path.split("/")

            # 必须包含 "organs" 且至少有 3 个部分
            if "organs" not in parts or len(parts) < 3:
                return

            # 找到第一个 "organs" 的位置
            first_organs_idx = parts.index("organs")

            # 检查是否符合标准格式：organs/D-Domain/organs/file.py
            if first_organs_idx + 1 < len(parts):
                domain_dir = parts[first_organs_idx + 1]

                # 只处理 D-Domain 格式的目录（D-Execution, D-Economy, etc.）
                if not domain_dir.startswith("D-") or domain_dir.endswith(".py"):
                    return

                # 确保路径中有第二个 "organs" 目录（标准格式）
                if "organs" not in parts[first_organs_idx + 2 :]:
                    return

                # 使用 PathResolver 获取标准数据路径
                # domain_dir 格式: D-Execution -> execution
                domain_name = domain_dir[2:].lower()  # 去掉 "D-" 前缀并小写

                try:
                    from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

                    data_path = PathResolver.get_db_dir() / "organs" / domain_name
                    data_path.mkdir(parents=True, exist_ok=True)
                except ImportError:
                    # Fallback: 直接使用标准路径
                    from pathlib import Path

                    root_path = os.environ.get("BOS_ROOT", ".")
                    data_path = Path(root_path) / "data" / "db" / "organs" / domain_name
                    data_path.mkdir(parents=True, exist_ok=True)

        except OSError as e:
            _log.debug(
                f"⚠️ [BaseMembrane] Skipped data directory creation for {self.metadata_path}: {e}"
            )

    def _safe_add_column(self, conn, table_name: str, column_name: str, column_def: str) -> None:
        """Safely add a column to a table, skipping if it already exists.

        Executes an ALTER TABLE ADD COLUMN statement only when the column
        is not present in the table schema, preventing SQL errors from
        duplicate column definitions.

        Args:
            conn: An active sqlite3 database connection.
            table_name: The name of the table to modify.
            column_name: The name of the column to add.
            column_def: The SQL column definition (e.g., "TEXT DEFAULT ''").
        """
        cursor = conn.execute(f"PRAGMA table_info({table_name})")
        columns = [row[1] for row in cursor.fetchall()]
        if column_name not in columns:
            conn.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_def}")
            _log.info(f"✅ [BaseMembrane] Added column {column_name} to table {table_name}")

    # initialize(), _discover_security_gateway(), and shutdown() are provided
    # by LifecycleMixin (see nucleus/Z-Spore/init/lifecycle_mixin.py).

    def call(self, action: str, params: dict[str, Any] = None) -> dict[str, Any]:
        """
        统一的动作调用接口。
        子类应实现 _handle_{action} 方法。
        """
        # [PB-5] 物理限流检查 (RPS Protection)
        self._check_rate_limit()

        # [PB-5] 能耗熔断检查 (EU Protection)
        self._check_circuit_breaker()

        # 执行代谢检查 (跨膜税)
        self._constraint_check(f"action_call: {action}")

        # 动态分发到子类处理方法
        handler_name = f"_handle_{action}"
        if hasattr(self, handler_name):
            handler = getattr(self, handler_name)
            try:
                return handler(params or {})
            except Exception as e:  # noqa: BLE001 - fold arbitrary organ handler failures into error payloads
                _log.debug("[BaseMembrane] Handler error for action '%s': %s", action, e)
                return {"status": "error", "message": f"Handler error: {str(e)}"}
        return {
            "status": "error",
            "message": f"Action '{action}' not implemented in {self.organ_name}",
        }

    def _constraint_check(self, operation: str = "unknown") -> None:
        """
        增强版约束检查

        1. 验证操作合规性 (不可旁路)
        2. 执行 ON_ACCESS 钩子
        3. 扣除代谢税
        4. 记录审计日志
        """
        if Operation is None:
            # Fallback: MembraneValidator 不可用，但仍须扣代谢税保证能耗上报
            self._deduct_metabolic_tax(0.1)
            return

        # 创建操作对象
        op = Operation(
            id=str(uuid.uuid4()),
            source=self.metadata_path,
            target=operation,
            operation_type="constraint_check",
            payload={},
        )

        # ON_ACCESS 验证 (不可旁路)
        if self._trigger_engine and not self._trigger_engine.on_access(op):
            if self._audit_logger:
                self._audit_logger.log_access_denied(
                    operation_id=op.id,
                    source=op.source,
                    target=op.target,
                    reason="Blocked by ON_ACCESS hook",
                )
            raise MembraneViolationError(
                f"Operation {operation} blocked by ON_ACCESS hook",
                constraint_id="ON_ACCESS_HOOK",
                severity="error",
            )

        # Membrane 验证 (不可旁路)
        if self._validator:
            result = self._validator.validate_operation(op)
            if not result.success:
                self._handle_violation(result, op)
                return

        # [RFC-004] Immunity Shield: 检查当前 Trace 是否处于隔离状态 (不可旁路)
        try:
            ctx = _TRACE_CONTEXT.get()
            if ctx and "trace_id" in ctx:
                trace_id = ctx["trace_id"]
                # 动态导入 TraceAnalyzer 避免循环依赖
                TraceAnalyzer = __import__(
                    "organs.D_Immunity.organs.trace_analyzer", fromlist=["analyzer"]
                ).analyzer
                if TraceAnalyzer.is_quarantined(trace_id):
                    _log.critical(
                        "🛡️ [Immunity Shield] Blocking request from QUARANTINED trace: %s", trace_id
                    )
                    raise PermissionError(
                        f"Immunity Shield: Trace {trace_id} is quarantined. Operation {operation} blocked."
                    )
        except (ImportError, KeyError, AttributeError):
            pass

        # 扣除代谢税
        self._deduct_metabolic_tax(0.1)

        # Runtime behavior hook (non-blocking, injected by D-Immunity)
        if _MEMBRANE_RUNTIME_HOOK is not None:
            try:
                agent_id = getattr(self, "organ_id", "UNKNOWN")
                _MEMBRANE_RUNTIME_HOOK(self.organ_name, str(agent_id), operation)
            except (
                AttributeError,
                TypeError,
            ) as e:  # DEBT-011-fix: Specific exception types for runtime hook
                _log.debug("[BaseMembrane] Runtime hook error (non-fatal): %s", e)

    _reporting_energy = False
    _load_cache = (0.0, 0.0)  # (load, timestamp)
    _energy_acc: dict[str, float] = {}  # {organ_id: total_accumulated}
    _acc_lock = threading.RLock()  # [PB-6] Use RLock to prevent deadlocks on nested calls

    # [PB-5] 限流令牌桶 (Token Bucket)
    _rate_limiter_buckets: dict[
        str, dict[str, float]
    ] = {}  # {organ_id: {"tokens": float, "last_refill": float}}
    _bucket_lock = threading.Lock()
    _DEFAULT_RATE = 10.0  # 每秒生成的令牌数 (RPS)
    _DEFAULT_CAPACITY = 20.0  # 桶容量

    # [PB-5] EU 熔断器 (Circuit Breaker)
    _energy_windows: dict[str, list[tuple[float, float]]] = {}  # {organ_id: [(timestamp, amount)]}
    _MAX_EU_PER_WINDOW = 50.0  # 窗口内最大能耗
    _WINDOW_SIZE_S = 60.0  # 窗口大小 (秒)

    def _check_circuit_breaker(self) -> None:
        """[PB-5] 检查是否触发能耗熔断。"""
        now = time.time()
        with BaseMembrane._acc_lock:
            history = BaseMembrane._energy_windows.get(self.organ_id, [])
            # 1. 清理过期记录
            history = [h for h in history if now - h[0] <= self._WINDOW_SIZE_S]

            # 2. 计算当前窗口总能耗
            total_eu = sum(h[1] for h in history)
            if total_eu > self._MAX_EU_PER_WINDOW:
                _log.critical(
                    f"🔥 [Circuit Breaker] Tripped for {self.organ_name}! Total EU in window: {total_eu:.2f}"
                )
                raise PermissionError(
                    f"Circuit breaker tripped for {self.organ_name}. Energy starvation guard active."
                )

            BaseMembrane._energy_windows[self.organ_id] = history

    def _check_rate_limit(self) -> None:
        """[PB-5] 执行令牌桶限流检查。"""
        now = time.time()
        with BaseMembrane._bucket_lock:
            bucket = BaseMembrane._rate_limiter_buckets.get(self.organ_id)
            if bucket is None:
                bucket = {"tokens": self._DEFAULT_CAPACITY, "last_refill": now}
                BaseMembrane._rate_limiter_buckets[self.organ_id] = bucket

            # 1. 回补令牌
            elapsed = now - bucket["last_refill"]
            refill_amount = elapsed * self._DEFAULT_RATE
            bucket["tokens"] = min(self._DEFAULT_CAPACITY, bucket["tokens"] + refill_amount)
            bucket["last_refill"] = now

            # 2. 消耗令牌 (每次 call 消耗 1 个令牌)
            if bucket["tokens"] >= 1.0:
                bucket["tokens"] -= 1.0
            else:
                _log.warning(f"🛑 [Membrane Shield] Rate limit exceeded for {self.organ_name}")
                raise PermissionError(
                    f"Rate limit exceeded for organ {self.organ_name} ({self.organ_id[:8]})"
                )

    def _deduct_metabolic_tax(self, amount: float = 0.1) -> None:
        """[REQ-L3] 扣除代谢能量税（微欧级精细计量）。"""
        now = time.time()

        # 1. 缓存系统负载获取 (1s 精度)
        with BaseMembrane._acc_lock:
            load_val, last_time = BaseMembrane._load_cache
            if now - last_time > 1.0:
                try:
                    load_val = os.getloadavg()[0]
                    BaseMembrane._load_cache = (load_val, now)
                except (OSError, AttributeError):
                    load_val = 0.5

        # 2. 动态调整税率 (微欧级精度: 6位小数)
        multiplier = 1.0 + (load_val / 4.0)
        tax = round(amount * multiplier, 6)
        self.energy_consumed += tax

        # 3. 记录到熔断器流水
        with BaseMembrane._acc_lock:
            if self.organ_id not in BaseMembrane._energy_windows:
                BaseMembrane._energy_windows[self.organ_id] = []
            BaseMembrane._energy_windows[self.organ_id].append((now, tax))

        # 4. 累积上报 (Throttling: 每累积 1.0 EU 或每 5s 上报一次)
        with BaseMembrane._acc_lock:
            acc = BaseMembrane._energy_acc.get(self.organ_id, 0.0) + tax
            BaseMembrane._energy_acc[self.organ_id] = acc

            # [REQ-L3] 如果单次税额 > 0.5 (Heavy Call), 记录微欧流水
            if tax > 0.05:
                _log.debug(f"🔋 [Metabolism] micro-tax: {tax:.6f} EU for {self.organ_name}")

            should_report = acc >= 1.0 or (now % 5.0 < 0.1)

            if should_report and not BaseMembrane._reporting_energy:
                BaseMembrane._reporting_energy = True
                try:
                    to_report = acc
                    BaseMembrane._energy_acc[self.organ_id] = 0.0
                    self._report_to_economy(to_report)
                finally:
                    BaseMembrane._reporting_energy = False

    def _generate_trace_id(self) -> str:
        """生成唯一的 trace_id 用于幂等追踪"""
        return f"energy-{uuid.uuid4().hex[:16]}"

    def _publish_energy_event(self, amount: float, trace_id: str) -> bool:
        """[Phase 5] 通过 EventBus 发布能量消耗事件。

        Returns:
            True if event was published successfully, False otherwise (EventBus unavailable)
        """
        try:
            from nucleus.Z_Microkernel.organs.event_bus import (
                BosEvent,
                EventType,
                get_event_bus,
            )

            event_bus = get_event_bus()
            if event_bus is None:
                return False

            event = BosEvent(
                event_type=EventType.ENERGY_DEBITED,
                source="base_membrane",
                target="economy",
                trace_id=trace_id,
                payload={
                    "account": self.organ_name,
                    "agent_id": self.organ_id,
                    "amount": amount,
                    "operation": "MEMBRANE_PHYSICAL_TAX",
                    "reason": f"Dynamic metabolic tax for {self.organ_name}",
                },
            )
            event_bus.publish_sync(event)
            _log.debug(
                "[BaseMembrane] Published ENERGY_DEBITED: %.6f EU for %s, trace=%s",
                amount,
                self.organ_name,
                trace_id,
            )
            return True
        except (ImportError, ModuleNotFoundError, AttributeError, OSError):
            return False

    def _report_to_economy(self, amount: float) -> None:
        """上报能量消耗到 D-Economy

        [Phase 5] 使用 EventBus 发布 ENERGY_DEBITED 事件解耦能量流动。
        保留对 Coordinator 的直接调用作为 fallback。
        使用统一的 trace_id 确保幂等性去重。
        """
        # 生成统一的 trace_id（EventBus 和 Coordinator 使用相同的 key）
        trace_id = self._generate_trace_id()

        # [Phase 5] 首先尝试通过 EventBus 发布能量消耗事件
        event_published = self._publish_energy_event(amount, trace_id)

        # 如果 EventBus 可用，则不需要直接调用 Coordinator
        if event_published:
            return

        # Fallback: 使用直接调用 (ARCH-02 compliant)
        # 传递 trace_id 以便 EnergyLedger 进行幂等性检查
        try:
            Coordinator = _load_coordinator_class()
            if Coordinator is None:
                return

            # 使用 bos:// 寻址调用
            uri = "bos://economy/ledger/consume"
            params = {
                "account": self.organ_name,
                "agent_id": self.organ_id,
                "amount": amount,
                "operation": "MEMBRANE_PHYSICAL_TAX",
                "reason": f"Dynamic metabolic tax for {self.organ_name}",
                "trace_id": trace_id,
            }

            import asyncio
            import inspect

            result = Coordinator.call(uri, params)
            if inspect.isawaitable(result):
                try:
                    loop = asyncio.get_running_loop()
                except RuntimeError:
                    try:
                        asyncio.run(result)
                    except (
                        RuntimeError,
                        asyncio.CancelledError,
                    ) as e:  # DEBT-011-fix: Specific asyncio exceptions
                        if inspect.iscoroutine(result):
                            result.close()
                        _log.debug("[BaseMembrane] Async call cancelled: %s", e)
                else:
                    loop.create_task(result)

        except (
            ConnectionError,
            OSError,
            AttributeError,
        ) as e:  # DEBT-011-fix: Network + sentinel exceptions
            _log.warning("[BaseMembrane] Network error in energy report: %s", e)

    def _pre_write_check(self, operation: str, payload: dict[str, Any]) -> bool:
        """
        写前检查

        Args:
            operation: 操作名称
            payload: 写入数据

        Returns:
            bool: 是否允许写入
        """
        op = Operation(
            id=str(uuid.uuid4()),
            source=self.metadata_path,
            target=operation,
            operation_type="write",
            payload=payload,
        )

        if self._trigger_engine:
            if not self._trigger_engine.pre_write(op):
                if self._audit_logger:
                    self._audit_logger.log_access_denied(
                        operation_id=op.id,
                        source=op.source,
                        target=op.target,
                        reason="Blocked by PRE_WRITE hook",
                    )
                return False

        return True

    def _post_write_audit(self, operation: str, payload: dict[str, Any], result: Any) -> None:
        """
        写后审计

        Args:
            operation: 操作名称
            payload: 写入数据
            result: 操作结果
        """
        op = Operation(
            id=str(uuid.uuid4()),
            source=self.metadata_path,
            target=operation,
            operation_type="write",
            payload=payload,
            context={"result": result},
        )

        if self._trigger_engine:
            self._trigger_engine.post_write(op)

        if self._audit_logger:
            self._audit_logger.log_operation_validated(
                operation_id=op.id,
                source=op.source,
                target=op.target,
                success=True,
                details={"operation": operation, "result": result},
            )

    def _handle_violation(self, result, op: Operation) -> None:
        """
        处理违规行为

        Args:
            result: 验证结果
            op: 操作对象
        """
        # 记录违规
        if self._audit_logger:
            self._audit_logger.log_constraint_violation(
                operation_id=op.id,
                source=op.source,
                target=op.target,
                constraint_id=result.constraint_id or "UNKNOWN",
                message=result.message,
                severity=result.severity,
            )

        # 报告到免疫系统
        self._report_to_immunity(result)

        # 抛出异常阻止操作
        raise MembraneViolationError(
            result.message,
            constraint_id=result.constraint_id,
            severity=result.severity,
            details=result.details,
        )

    def _report_to_immunity(self, result: Any) -> None:
        """报告到免疫系统"""
        try:
            _report_threat(
                event_type="MEMBRANE_VIOLATION",
                source=self.metadata_path,
                detail=result.message,
                level=2 if result.severity == "warning" else 3,
            )
        except (sqlite3.Error, OSError) as e:  # DEBT-011-fix: DB/IO exceptions
            _log.warning("[BaseMembrane] Failed to report to immunity: %s", e)
