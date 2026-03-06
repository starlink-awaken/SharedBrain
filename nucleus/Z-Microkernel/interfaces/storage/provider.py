from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple, Union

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
    def execute(self, sql: str, params: Union[Tuple, Dict] = ()) -> None:
        """执行单条非查询 SQL"""
        pass
        
    @abstractmethod
    def execute_many(self, sql: str, params_list: List[Union[Tuple, Dict]]) -> None:
        """批量执行 SQL"""
        pass
        
    @abstractmethod
    def query(self, sql: str, params: Union[Tuple, Dict] = ()) -> List[Dict[str, Any]]:
        """执行查询并返回字典列表格式的数据"""
        pass
        
    @abstractmethod
    def query_one(self, sql: str, params: Union[Tuple, Dict] = ()) -> Optional[Dict[str, Any]]:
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
    def get(self, key: str) -> Optional[str]:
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
    def read_blob(self, path: str) -> Optional[bytes]:
        """读取二进制数据"""
        pass
        
    @abstractmethod
    def delete_blob(self, path: str) -> bool:
        """删除数据块"""
        pass

