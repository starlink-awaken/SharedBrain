from __future__ import annotations

"""
---
Type: Interface
Status: Active
Layer: L0
Summary: Root storage provider interface defining connection lifecycle and health management
Owner: bos-core
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Provider ≡ Module
# 内涵 ≝ {Provider}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Provider)}
# 功能 ⊢ {Init_Provider, Execute_Provider, Validate_Provider}
# =============================================================================
from abc import ABC, abstractmethod
from typing import Any


class IStorageProvider(ABC):
    """
    通用数据访问层 (DAL) 的根接口。
    用于管理连接生命周期与健康状态。
    """

    @abstractmethod
    def connect(self) -> None:
        """建立存储连接"""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """安全断开存储连接"""
        pass

    @abstractmethod
    def is_healthy(self) -> bool:
        """探测存储引擎健康状态"""
        pass


class IRelationalProvider(IStorageProvider):
    """
    关系型/结构化数据抽象接口 (e.g. SQLite, PostgreSQL)
    """

    @abstractmethod
    def execute(self, sql: str, params: tuple | dict = ()) -> None:
        """执行单条非查询 SQL"""
        pass

    @abstractmethod
    def execute_many(self, sql: str, params_list: list[tuple | dict]) -> None:
        """批量执行 SQL"""
        pass

    @abstractmethod
    def query(self, sql: str, params: tuple | dict = ()) -> list[dict[str, Any]]:
        """执行查询并返回字典列表格式的数据"""
        pass

    @abstractmethod
    def query_one(self, sql: str, params: tuple | dict = ()) -> dict[str, Any] | None:
        """执行查询并返回单行记录"""
        pass

    @abstractmethod
    def begin_transaction(self) -> Any:
        """开启事务 (可配合 with 上下文使用)"""
        pass


class IKVProvider(IStorageProvider):
    """
    键值对无模式数据抽象接口 (e.g. Redis, Memory Dict)
    """

    @abstractmethod
    def get(self, key: str) -> str | None:
        """获取值"""
        pass

    @abstractmethod
    def set(self, key: str, value: str, expire_seconds: int = 0) -> None:
        """设置值，可选过期时间"""
        pass

    @abstractmethod
    def delete(self, key: str) -> bool:
        """删除键"""
        pass


class IBlobProvider(IStorageProvider):
    """
    二进制/大型文件产物抽象接口 (e.g. Local FS, S3)
    """

    @abstractmethod
    def write_blob(self, path: str, data: bytes) -> str:
        """写入二进制数据，返回唯一访问 URI"""
        pass

    @abstractmethod
    def read_blob(self, path: str) -> bytes | None:
        """读取二进制数据"""
        pass

    @abstractmethod
    def delete_blob(self, path: str) -> bool:
        """删除数据块"""
        pass
