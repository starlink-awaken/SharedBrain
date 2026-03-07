"""
---
Type: interface
Status: active
Layer: nucleus/interfaces
Summary: BOS URI model and parser for the bos://domain/resource/action scheme
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/organ-contract-v1.md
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
import logging
import uuid

from pydantic import BaseModel, Field

_log = logging.getLogger(__name__)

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
