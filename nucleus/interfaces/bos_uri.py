"""
---
Type: interface
Status: active
Layer: nucleus/interfaces
Summary: BOS URI model and parser — supports bos://[node-id/]domain/resource/action scheme
Owner: SharedBrain
Version: 2.0.0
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


# bos_uri.py
from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass, field

from pydantic import BaseModel, Field

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# J1: Extended BOS-URI with optional node-id for cross-node routing
# ---------------------------------------------------------------------------


@dataclass
class ParsedBOSURI:
    """Parsed representation of bos://[node-id/]domain/resource[/action][?params]."""

    node_id: str | None  # None = local routing
    domain: str  # e.g. "execution"
    resource: str  # e.g. "tasks"
    action: str  # e.g. "submit" (defaults to "default")
    params: dict[str, str] = field(default_factory=dict)
    raw: str = ""


def parse_bos_uri(uri: str) -> ParsedBOSURI:
    """Parse bos://[node-id/]domain/resource[/action][?params].

    Node-id detection: if the first path segment does NOT contain a dot or
    colon (i.e. looks like a domain name / IP that would need a separator),
    it is ambiguous. We identify a node-id segment when the URI contains ≥ 4
    path segments (node_id/domain/resource/action) OR when the first segment
    is explicitly a UUID / node identifier (contains hyphens of UUID form).
    For simplicity the heuristic is: 4+ segments → first is node_id; 3
    segments → domain/resource/action; 2 segments → domain/resource.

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
    path_part = uri[len("bos://"):]

    # Split off query string
    params: dict[str, str] = {}
    if "?" in path_part:
        path_part, query_part = path_part.split("?", 1)
        for pair in query_part.split("&"):
            if "=" in pair:
                k, v = pair.split("=", 1)
                params[k.strip()] = v.strip()

    segments = [s for s in path_part.strip("/").split("/") if s]

    if len(segments) < 2:  # noqa: PLR2004
        raise ValueError(
            f"BOS URI requires at least domain/resource — got: {uri!r}"
        )

    # Detect node-id: 4+ segments ⟹ node_id present; also detect UUID-style
    # first segment (contains 2+ hyphens).
    def _looks_like_node_id(segment: str) -> bool:
        return segment.count("-") >= 2 or segment.startswith("node-")  # noqa: PLR2004

    node_id: str | None = None
    if len(segments) >= 4:  # noqa: PLR2004
        node_id = segments[0]
        segments = segments[1:]
    elif len(segments) == 3 and _looks_like_node_id(segments[0]):  # noqa: PLR2004
        node_id = segments[0]
        segments = segments[1:]

    domain = segments[0]
    resource = segments[1] if len(segments) > 1 else ""
    action = segments[2] if len(segments) > 2 else "default"  # noqa: PLR2004

    return ParsedBOSURI(
        node_id=node_id,
        domain=domain,
        resource=resource,
        action=action,
        params=params,
        raw=raw,
    )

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
            raise ValueError(
                f"Invalid format. Expected bos://domain/resource/[action], got '{uri_str}'"
            )

        # 从 query 中提取 trace_id 和 span_id（如果存在）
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

    def spawn_child(self, new_domain: str, new_resource: str, new_action: str = None) -> "BOSUri":
        """生成子调用的 URI，继承 trace_id，生成新的 span_id"""
        return BOSUri(
            domain=new_domain,
            resource=new_resource,
            action=new_action,
            trace_id=self.trace_id,
            span_id=uuid.uuid4().hex[:16],
        )

    def __str__(self) -> str:
        """还原为 URI 字符串（将 trace_id 和 span_id 编码回 query）"""
        base = f"bos://{self.domain}/{self.resource}"
        if self.action:
            base += f"/{self.action}"

        full_query = self.query.copy()
        full_query["trace_id"] = self.trace_id
        full_query["span_id"] = self.span_id

        q_str = "&".join([f"{k}={v}" for k, v in full_query.items()])
        return f"{base}?{q_str}"

    def to_canonical(self) -> str:
        """返回规范化路径（不含 query），用于路由查找"""
        base = f"{self.domain}/{self.resource}"
        if self.action:
            base += f"/{self.action}"
        return base
