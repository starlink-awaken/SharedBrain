"""
---
Type: interface
Status: active
Layer: nucleus/interfaces
Summary: BOS URI model and parser — supports bos://[node-id/]domain/resource/action scheme
Owner: SharedBrain
Version: 2.1.0
Authority: nucleus/Z-Microkernel/AGENTS.md
---
"""

from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass, field
from contextvars import ContextVar
from typing import Any

from pydantic import BaseModel, Field

_log = logging.getLogger(__name__)

# --- [RFC-001/010] 全局追踪单例 (SSOT) ---
# 必须下沉至此以确保跨进程/模块物理唯一性，避免循环导入。
_TRACE_CONTEXT: ContextVar[dict[str, Any]] = ContextVar("bos_trace_context", default={})

@dataclass
class ParsedBOSURI:
    """Parsed representation of bos://[node-id/]domain/resource[/action][?params]."""
    node_id: str | None
    domain: str
    resource: str
    action: str
    params: dict[str, str] = field(default_factory=dict)
    raw: str = ""

class BOSUri(BaseModel):
    """
    SharedBrain B-OS 统一资源标识符 (BOS-URI) 模型。
    规范: bos://{domain}/{resource}/{action}[?{query}]
    """
    scheme: str = Field(default="bos", pattern="^bos$")
    domain: str = Field(..., description="功能域 (e.g., economy, execution)")
    resource: str = Field(..., description="特定器官或资源 (e.g., ledger, orchestrator)")
    action: str | None = Field(None, description="执行的语义动作 (e.g., consume, resolve)")
    query: dict[str, str] = Field(default_factory=dict, description="可选查询参数")

    # 神经追踪元数据
    trace_id: str = Field(default_factory=lambda: uuid.uuid4().hex, description="全链路追踪 ID")
    span_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:16], description="当前跨度 ID")

    @classmethod
    def parse(cls, uri_str: str) -> BOSUri:
        if not uri_str.startswith("bos://"):
            raise ValueError(f"Invalid scheme. Expected 'bos://', got '{uri_str}'")

        path_part = uri_str[6:]
        query_params = {}
        if "?" in path_part:
            path_part, query_part = path_part.split("?", 1)
            for pair in query_part.split("&"):
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    query_params[k] = v

        parts = path_part.strip("/").split("/")
        if len(parts) < 2:
            raise ValueError(f"Invalid format. Expected bos://domain/resource/[action], got '{uri_str}'")

        trace_id = query_params.pop("trace_id", uuid.uuid4().hex)
        span_id = query_params.pop("span_id", uuid.uuid4().hex[:16])

        return cls(
            domain=parts[0],
            resource=parts[1],
            action=parts[2] if len(parts) > 2 else None,
            query=query_params,
            trace_id=trace_id,
            span_id=span_id,
        )

    def __str__(self) -> str:
        base = f"bos://{self.domain}/{self.resource}"
        if self.action:
            base += f"/{self.action}"
        full_query = self.query.copy()
        full_query["trace_id"] = self.trace_id
        full_query["span_id"] = self.span_id
        q_str = "&".join([f"{k}={v}" for k, v in full_query.items()])
        return f"{base}?{q_str}"
