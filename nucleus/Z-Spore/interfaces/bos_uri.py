from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bos Uri ≡ Module
# 内涵 ≝ {Bos, Uri}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, BosUri)}
# 功能 ⊢ {Bos_Uri, Init_Bos, Validate_Uri}
# =============================================================================



import logging
import uuid
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, Field

_log = logging.getLogger(__name__)

# --- [RFC-001/010] 全局追踪单例 (SSOT) ---
# 必须下沉至此以确保跨进程/模块物理唯一性，避免循环导入。
_TRACE_CONTEXT: ContextVar[dict[str, Any] | None] = ContextVar("bos_trace_context", default=None)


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
            raise ValueError(
                f"Invalid format. Expected bos://domain/resource/[action], got '{uri_str}'"
            )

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

    def to_canonical(self) -> str:
        """返回规范化的路径字符串（不含 scheme, query 或 trace IDs）。"""
        res = f"{self.domain}/{self.resource}"
        if self.action:
            res += f"/{self.action}"
        return res

    def spawn_child(
        self,
        domain: str,
        resource: str,
        action: str | None = None,
        query: dict[str, str] | None = None,
    ) -> BOSUri:
        """创建一个子跨度 URI，继承当前 trace_id。"""
        return BOSUri(
            domain=domain,
            resource=resource,
            action=action,
            query=query or {},
            trace_id=self.trace_id,
            span_id=uuid.uuid4().hex[:16],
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


def parse_bos_uri(uri: str) -> ParsedBOSURI:
    """Parse bos://[node-id/]domain/resource[/action][?params].

    Parameters
    ----------
    uri:
        The raw BOS URI string.

    Returns
    -------
    ParsedBOSURI
        Parsed components. ``node_id`` is ``None`` for local URIs.
    """
    if not uri.startswith("bos://"):
        raise ValueError(f"Invalid BOS URI scheme — expected bos://, got: {uri!r}")

    raw = uri
    path_part = uri[len("bos://") :]

    # Split off query string
    params: dict[str, str] = {}
    if "?" in path_part:
        path_part, query_part = path_part.split("?", 1)
        for pair in query_part.split("&"):
            if "=" in pair:
                k, v = pair.split("=", 1)
                params[k.strip()] = v.strip()

    segments = [s for s in path_part.strip("/").split("/") if s]

    if len(segments) < 2:
        raise ValueError(f"BOS URI requires at least domain/resource — got: {uri!r}")

    # Detect node-id: 4+ segments ⟹ node_id present
    def _looks_like_node_id(segment: str) -> bool:
        return segment.count("-") >= 2 or segment.startswith("node-")

    node_id: str | None = None
    if len(segments) >= 4:
        node_id = segments[0]
        segments = segments[1:]
    elif len(segments) == 3 and _looks_like_node_id(segments[0]):
        node_id = segments[0]
        segments = segments[1:]

    domain = segments[0]
    resource = segments[1] if len(segments) > 1 else ""
    action = segments[2] if len(segments) > 2 else "default"

    return ParsedBOSURI(
        node_id=node_id,
        domain=domain,
        resource=resource,
        action=action,
        params=params,
        raw=raw,
    )
