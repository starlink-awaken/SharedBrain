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
from typing import TYPE_CHECKING, Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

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

# Import Interface
if "BOS_ROOT" in os.environ:
    _bos_root = os.environ.get("BOS_ROOT", "")
    if _bos_root:
        sys.path.insert(0, _bos_root)
else:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

from nucleus.interfaces import IOrgan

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
    db_path = os.path.join(os.environ.get("BOS_ROOT", "."), str(ProjectPaths.get_db_path("immunity", "threats.db")))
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
    except Exception:  # noqa: BLE001 — fail-open security reporter; DB may be unavailable at any time
        if os.environ.get("BOS_DEBUG"):
            _log.info("⚠️ [BaseMembrane] Failed to report threat: {e}")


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
            _log.info("🛑 [Membrane Sandbox] 非法调用拦截: {detail}")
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
    except Exception:  # noqa: BLE001 — sys.addaudithook raises RuntimeError once hooks are frozen; cannot narrow further
        pass

# Membrane 验证系统导入
# TYPE_CHECKING block for type annotations only (avoids circular import at runtime)
if TYPE_CHECKING:
    from ..membrane.audit_logger import AuditLogger
    from ..membrane.exceptions import MembraneViolationError
    from ..membrane.membrane_validator import MembraneValidator, Operation
    from ..membrane.trigger_engine import HookPhase, TriggerEngine

try:
    from ..membrane.audit_logger import AuditLogger
    from ..membrane.exceptions import MembraneViolationError
    from ..membrane.membrane_validator import MembraneValidator, Operation
    from ..membrane.trigger_engine import HookPhase, TriggerEngine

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
    """
    所有 B-OS 器官的基础膜层。
    实现 IOrgan 接口，提供生命周期管理、安全沙盒和能量计量。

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
                except Exception:  # noqa: BLE001 — spec loader is third-party/dynamic; catch-all is intentional
                    _log.info("⚠️ [BaseMembrane] Failed to load spec {spec_path}: {e}")

        cls._validator = validator
        cls._trigger_engine = trigger_engine
        cls._audit_logger = audit_logger
        cls._membrane_system_initialized = True

        _log.info("✅ [BaseMembrane] Membrane system initialized with {len(spec_paths or [])} specs")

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

    def _ensure_data_directory(self) -> None:
        """确保器官的 data/ 目录存在

        只处理符合标准格式的路径：
        - organs/D-Domain/organs/file.py -> organs/D-Domain/data/
        - D-Domain/organs/file.py -> organs/D-Domain/data/

        忽略不符合规范的路径，避免创建错误的目录结构。
        """
        if self.metadata_path == "unknown" or "organs/" not in self.metadata_path:
            return

        from pathlib import Path

        try:
            # 路径推导: organs/D-Domain/organs/file.py -> organs/D-Domain/data/
            parts = self.metadata_path.split("/")

            # 必须包含 "organs" 且至少有 3 个部分
            if "organs" not in parts or len(parts) < 3:
                return

            # 找到第一个 "organs" 的位置
            first_organs_idx = parts.index("organs")

            # 检查是否符合标准格式：organs/D-Domain/organs/file.py
            # Domain 目录必须以 D- 开头
            if first_organs_idx + 1 < len(parts):
                domain_dir = parts[first_organs_idx + 1]

                # 只处理 D-Domain 格式的目录（D-Execution, D-Economy, etc.）
                # 忽略 .py 文件名或其他非 Domain 目录
                if not domain_dir.startswith("D-") or domain_dir.endswith(".py"):
                    return

                # 确保路径中有第二个 "organs" 目录（标准格式）
                # organs/D-Domain/organs/file.py
                if "organs" not in parts[first_organs_idx + 2:]:
                    return

                root_path = os.environ.get("BOS_ROOT", ".")
                data_path = Path(root_path) / "organs" / domain_dir / "data"
                data_path.mkdir(parents=True, exist_ok=True)
        except OSError as e:
            _log.debug(f"⚠️ [BaseMembrane] Skipped data directory creation for {self.metadata_path}: {e}")

    def _safe_add_column(self, conn, table_name: str, column_name: str, column_def: str) -> None:
        """安全地为表添加列（如果不存在）"""
        cursor = conn.execute(f"PRAGMA table_info({table_name})")
        columns = [row[1] for row in cursor.fetchall()]
        if column_name not in columns:
            conn.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_def}")
            _log.info("✅ [BaseMembrane] Added column {column_name} to table {table_name}")

    def initialize(self) -> None:
        """IOrgan.initialize implementation"""
        self.status = "ACTIVE"
        # 尝试连接安全网关 (动态发现, M2-T4)
        try:
            self._security_gateway = self._discover_security_gateway()
        except Exception as exc:  # noqa: BLE001 — dynamic security gateway discovery (3-phase); discovery chain may raise unpredictably
            _log.info("⚠️ [BaseMembrane] Failed to connect security gateway: %s", exc)

    def _discover_security_gateway(self):
        """三阶段安全网关发现:
        1. 环境变量 BOS_SECURITY_GATEWAY (覆盖所有自动发现)
        2. SynapseRegistry.discover(capabilities=["security.gateway"])
        3. None (降级运行，跳过网关校验)
        """
        import os

        # 1. 环境变量
        gw_env = os.environ.get("BOS_SECURITY_GATEWAY")
        if gw_env:
            _log.debug("[BaseMembrane] Security gateway from env: %s", gw_env)
            return gw_env

        # 2. SynapseRegistry 动态发现
        try:
            from nucleus.Z_Microkernel.organs.synapse_registry import get_synapse_registry

            registry = get_synapse_registry()
            if registry is None:
                _log.debug("[BaseMembrane] Registry not available (stub/None)")
            else:
                records = registry.discover(required_capabilities=["security.gateway"])
                if records:
                    gw = records[0].synapse_id
                    _log.debug("[BaseMembrane] Security gateway discovered via registry: %s", gw)
                    return gw
        except Exception as exc:  # noqa: BLE001 — registry discovery is non-fatal
            _log.debug("[BaseMembrane] Registry discovery failed (non-fatal): %s", exc)

        # 3. None — 降级运行
        _log.debug("[BaseMembrane] No security gateway found, running without")
        return None

    def shutdown(self) -> None:
        """IOrgan.shutdown implementation"""
        self.status = "SHUTDOWN"

    def call(self, action: str, params: dict[str, Any] = None) -> dict[str, Any]:
        """
        统一的动作调用接口。
        子类应实现 _handle_{action} 方法。
        """
        # 执行代谢检查 (跨膜税)
        self._constraint_check(f"action_call: {action}")

        # 动态分发到子类处理方法
        handler_name = f"_handle_{action}"
        if hasattr(self, handler_name):
            handler = getattr(self, handler_name)
            try:
                return handler(params or {})
            except Exception as e:  # noqa: BLE001 — calls user-defined subclass handler; cannot predict exception types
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

        # 扣除代谢税
        self._deduct_metabolic_tax(0.1)

        # Runtime behavior hook (non-blocking, injected by D-Immunity)
        if _MEMBRANE_RUNTIME_HOOK is not None:
            try:
                agent_id = getattr(self, 'organ_id', 'UNKNOWN')
                _MEMBRANE_RUNTIME_HOOK(self.organ_name, str(agent_id), operation)
            except Exception:  # noqa: BLE001 — runtime hook is injected externally; cannot predict its exception types
                pass  # Never let monitoring break the membrane

    _reporting_energy = False

    def _deduct_metabolic_tax(self, amount: float = 0.1) -> None:
        """扣除代谢能量税（基于物理资源开销动态调整）"""

        # 基础税率
        tax = amount

        # 动态调整：基于 CPU 负载和进程资源使用
        try:
            import os
            import resource

            # 1. 获取系统平均负载 (1分钟)
            load1, _, _ = os.getloadavg()
            # 2. 获取当前进程的资源使用 (用户态+内核态 CPU 时间)
            usage = resource.getrusage(resource.RUSAGE_SELF)
            cpu_time = usage.ru_utime + usage.ru_stime

            # 动态罚分公式：基础税 * (1 + 系统负载因子 + 资源密集度因子)
            # 简化版：负载越高，扣费越狠
            multiplier = 1.0 + (load1 / 4.0) + (cpu_time / 1000.0)
            tax = round(amount * multiplier, 4)
        except (ImportError, AttributeError, OSError):
            pass

        self.energy_consumed += tax

        # 防止递归上报 (Metabolic Loop Recursion Guard)
        if not BaseMembrane._reporting_energy:
            BaseMembrane._reporting_energy = True
            try:
                self._report_to_economy(tax)
            finally:
                BaseMembrane._reporting_energy = False

    def _report_to_economy(self, amount: float) -> None:
        """上报能量消耗到 D-Economy"""
        try:
            # Boundary-crossing via single loader function (ARCH-02 compliant)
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
            }

            import asyncio
            import inspect
            result = Coordinator.call(uri, params)
            if inspect.iscoroutine(result):
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        loop.create_task(result)
                    else:
                        loop.run_until_complete(result)
                except Exception:  # noqa: BLE001 — asyncio loop state is unpredictable; broad catch protects the main flow
                    result.close()

        except Exception:  # noqa: BLE001 — energy reporting is best-effort; must not interrupt main business flow
            # 能量上报失败不应中断主业务流程，仅做记录
            if os.environ.get("BOS_DEBUG"):
                _log.info("⚠️ [BaseMembrane] Failed to report energy: {e}")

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

    def _report_to_immunity(self, result) -> None:
        """报告到免疫系统"""
        try:
            _report_threat(
                event_type="MEMBRANE_VIOLATION",
                source=self.metadata_path,
                detail=result.message,
                level=2 if result.severity == "warning" else 3,
            )
        except Exception:  # noqa: BLE001 — immunity reporting is best-effort; DB or network may be unavailable
            if os.environ.get("BOS_DEBUG"):
                _log.info("⚠️ [BaseMembrane] Failed to report to immunity: {e}")
