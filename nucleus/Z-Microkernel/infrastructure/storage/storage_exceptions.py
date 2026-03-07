"""
---
Type: Protocol
Status: Active
Layer: L2
Summary: Storage abstraction layer exception hierarchy for connection and transaction errors
Owner: bos-core
Version: 1.0.0
---
"""


class StorageException(Exception):
    """通用存储抽象层根异常"""
    pass

class StorageConnectionError(StorageException):
    """存储引擎连接异常"""
    pass

class EntityNotFoundError(StorageException):
    """查询不到目标实体异常"""
    pass

class TransactionFailedError(StorageException):
    """事务执行失败/回滚异常"""
    pass

class SchemaSyncError(StorageException):
    """结构化数据库 Schema 同步失败异常"""
    pass
