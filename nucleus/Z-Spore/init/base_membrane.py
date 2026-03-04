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
Authority: Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: L3
Constraint: "[!!] SYSTEM_BASE_SANDBOXED_WITH_METABOLIC_TAX"
---
"""
# 🧱 B-OS 基础细胞膜协议 (Base Membrane Protocol v1.3.0)
# 目的: 提供物理沙盒拦截、基于威胁等级的访问控制、以及强制性能量代谢（EU 计费）。

import os
import sqlite3
import sys
import threading
import time
from typing import Any

# Import Interface
if "BOS_ROOT" in os.environ:
    sys.path.insert(0, os.environ["BOS_ROOT"])
else:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))

from nucleus.interfaces import IOrgan

# 导入读写锁
try:
    from ..engine.rwlock import RWLock
    from ..engine.persistence_provider import PersistenceProvider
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
            if len(cls._cache) > 1000: # LRU 简易版：容量限制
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
    db_path = os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Immunity/data/threats.db")
    try:
        conn = PersistenceProvider.get_connection(db_path)
        with conn:
            conn.execute(
                "INSERT INTO security_events (event_type, source_node, detail, threat_level) VALUES (?, ?, ?, ?)",
                (event_type, source, detail, level),
            )
        conn.close()
    except Exception as e:
        if os.environ.get("BOS_DEBUG"):
            print(f"⚠️ [BaseMembrane] Failed to report threat: {e}")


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
            print(f"🛑 [Membrane Sandbox] 非法调用拦截: {detail}")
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
    except Exception:
        pass


import uuid


class BaseMembrane(IOrgan):
    """
    所有 B-OS 器官的基础膜层。
    实现 IOrgan 接口，提供生命周期管理、安全沙盒和能量计量。
    """

    _audit_hook_installed = False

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
        """确保器官的 data/ 目录存在"""
        if self.metadata_path == "unknown" or "organs/" not in self.metadata_path:
            return

        from pathlib import Path

        try:
            # 路径推导: organs/D-Domain/organs/file.py -> organs/D-Domain/data/
            parts = self.metadata_path.split("/")
            if "organs" in parts:
                idx = parts.index("organs")
                # 寻找 Domain 目录 (通常是 organs 下的第一级)
                if idx + 1 < len(parts):
                    domain_dir = parts[idx + 1]
                    root_path = os.environ.get("BOS_ROOT", ".")
                    data_path = Path(root_path) / "organs" / domain_dir / "data"
                    data_path.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print(f"⚠️ [BaseMembrane] Failed to create data directory: {e}")

    def _safe_add_column(self, conn, table_name: str, column_name: str, column_def: str) -> None:
        """安全地为表添加列（如果不存在）"""
        cursor = conn.execute(f"PRAGMA table_info({table_name})")
        columns = [row[1] for row in cursor.fetchall()]
        if column_name not in columns:
            conn.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_def}")
            print(f"✅ [BaseMembrane] Added column {column_name} to table {table_name}")

    def initialize(self) -> None:
        """IOrgan.initialize implementation"""
        self.status = "ACTIVE"
        # 尝试连接安全网关
        try:
            # 动态导入以避免循环依赖
            if "BOS_ROOT" in os.environ:
                sys.path.insert(0, os.environ["BOS_ROOT"])

            # TODO: 实现服务发现机制来获取 Security Gateway
            pass
        except Exception as e:
            print(f"⚠️ [BaseMembrane] Failed to connect security gateway: {e}")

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
            except Exception as e:
                return {"status": "error", "message": f"Handler error: {str(e)}"}

        return {
            "status": "error",
            "message": f"Action '{action}' not implemented in {self.organ_name}",
        }

    def _constraint_check(self, operation: str = "unknown") -> None:
        """进行约束检查并扣除代谢税"""
        self._deduct_metabolic_tax(0.1)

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
            # 使用标准化导入
            from organs.D_Execution.organs.execution_coordinator import Coordinator

            # 使用 bos:// 寻址调用
            uri = "bos://economy/ledger/consume"
            params = {
                "account": self.organ_name,
                "agent_id": self.organ_id,
                "amount": amount,
                "operation": "MEMBRANE_PHYSICAL_TAX",
                "reason": f"Dynamic metabolic tax for {self.organ_name}",
            }

            Coordinator.call(uri, params)

        except Exception as e:
            # 能量上报失败不应中断主业务流程，仅做记录
            if os.environ.get("BOS_DEBUG"):
                print(f"⚠️ [BaseMembrane] Failed to report energy: {e}")
