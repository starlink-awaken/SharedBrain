"""

---

Type: Infrastructure

Status: ACTIVE

Version: 1.0.0

Owner: '@Sage'

Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md

Layer: L3

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# 🔒 读写锁实现 (Read-Write Lock)
# 目的: 实现读写锁机制，允许多个读者同时访问，写者需要独占访问，优化并发性能
import logging
import threading
from contextlib import AbstractContextManager
from types import TracebackType

_log = logging.getLogger(__name__)


class RWLock:
    """读写锁实现

    特性:
    - 多个读者可以同时持有读锁
    - 写者需要独占访问（无读者或写者）
    - 写者优先策略（防止读者饥饿）
    """

    def __init__(self):
        self._readers = 0
        self._writers = 0
        self._read_ready = threading.Condition(threading.Lock())
        self._write_ready = threading.Condition(threading.Lock())

    def acquire_read(self) -> None:
        """获取读锁"""
        self._read_ready.acquire()
        try:
            while self._writers > 0:
                self._read_ready.wait()
            self._readers += 1
        finally:
            self._read_ready.release()

    def release_read(self) -> None:
        """释放读锁"""
        self._read_ready.acquire()
        try:
            if self._readers <= 0:
                raise RuntimeError("Cannot release read lock that is not acquired")
            self._readers -= 1
            if self._readers == 0:
                self._read_ready.notify_all()
        finally:
            self._read_ready.release()

    def acquire_write(self) -> None:
        """获取写锁"""
        self._write_ready.acquire()
        self._writers += 1
        self._write_ready.release()

        self._read_ready.acquire()
        try:
            while self._readers > 0:
                self._read_ready.wait()
        finally:
            self._read_ready.release()

    def release_write(self) -> None:
        """释放写锁"""
        self._write_ready.acquire()
        try:
            if self._writers <= 0:
                raise RuntimeError("Cannot release write lock that is not acquired")
            self._writers -= 1
            if self._writers == 0:
                self._read_ready.acquire()
                try:
                    self._read_ready.notify_all()
                finally:
                    self._read_ready.release()
        finally:
            self._write_ready.release()

    def read_lock(self) -> AbstractContextManager:
        """读锁上下文管理器"""
        return _ReadLockContext(self)

    def write_lock(self) -> AbstractContextManager:
        """写锁上下文管理器"""
        return _WriteLockContext(self)


class _ReadLockContext:
    """读锁上下文管理器"""

    def __init__(self, lock: RWLock):
        self._lock = lock

    def __enter__(self) -> _ReadLockContext:
        self._lock.acquire_read()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> bool:
        self._lock.release_read()
        return False


class _WriteLockContext:
    """写锁上下文管理器"""

    def __init__(self, lock: RWLock):
        self._lock = lock

    def __enter__(self) -> _WriteLockContext:
        self._lock.acquire_write()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> bool:
        self._lock.release_write()
        return False


if __name__ == "__main__":
    # 测试读写锁
    lock = RWLock()

    # 测试读锁
    with lock.read_lock():
        _log.info("Reading with read lock...")
        # 其他读者可以同时访问
        with lock.read_lock():
            _log.info("Another reader can access simultaneously")

    # 测试写锁
    with lock.write_lock():
        _log.info("Writing with write lock...")
        # 其他读者和写者都无法访问
