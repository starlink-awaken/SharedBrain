# bos_uri.py
from pydantic import BaseModel, Field, validator, HttpUrl
from typing import Optional, Any
import re

class BOSUri(BaseModel):
    """
    SharedBrain B-OS 统一资源标识符 (BOS-URI) 模型。
    规范: bos://{domain}/{resource}/{action}[?{query}]
    """
    scheme: str = Field(default="bos", pattern="^bos$")
    domain: str = Field(..., description="功能域 (e.g., economy, execution)")
    resource: str = Field(..., description="特定器官或资源 (e.g., ledger, orchestrator)")
    action: Optional[str] = Field(None, description="执行的语义动作 (e.g., consume, resolve)")
    query: dict[str, str] = Field(default_factory=dict, description="可选查询参数")

    @classmethod
    def parse(cls, uri_str: str) -> "BOSUri":
        """解析 URI 字符串为 BOSUri 对象"""
        if not uri_str.startswith("bos://"):
            raise ValueError(f"Invalid scheme. Expected 'bos://', got '{uri_str}'")
        
        # 移除 bos://
        path_part = uri_str[6:]
        
        # 处理 query
        query_params = {}
        if "?" in path_part:
            path_part, query_part = path_part.split("?", 1)
            for pair in query_part.split("&"):
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    query_params[k] = v
        
        # 处理 domain/resource/action
        parts = path_part.strip("/").split("/")
        if len(parts) < 2:
            raise ValueError(f"Invalid format. Expected bos://domain/resource/[action], got '{uri_str}'")
        
        return cls(
            domain=parts[0],
            resource=parts[1],
            action=parts[2] if len(parts) > 2 else None,
            query=query_params
        )

    def __str__(self) -> str:
        """还原为 URI 字符串"""
        base = f"bos://{self.domain}/{self.resource}"
        if self.action:
            base += f"/{self.action}"
        if self.query:
            q_str = "&".join([f"{k}={v}" for k, v in self.query.items()])
            base += f"?{q_str}"
        return base

    def to_canonical(self) -> str:
        """返回规范化路径（不含 query），用于路由查找"""
        base = f"{self.domain}/{self.resource}"
        if self.action:
            base += f"/{self.action}"
        return base
