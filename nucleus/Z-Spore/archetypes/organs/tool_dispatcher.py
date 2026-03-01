"""
---
Type: Interface
Status: SCAFFOLD
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: D-Execution/rules/tool_invocation.md
Layer: L3
Constraint: "[!!] DISPATCHER_INTERFACE_ONLY"
---
"""
# ⚙️ 工具分发器接口 (Tool Dispatcher Interface)
# 职责: 负责物理突触工具（Synapses）的精准调用与 EU 计费审计。

from abc import ABC, abstractmethod
from typing import Dict, Any

class IToolDispatcher(ABC):
    @abstractmethod
    def invoke_tool(self, tool_id: str, action: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """物理唤起指定突触并返回执行结果"""
        raise NotImplementedError

    @abstractmethod
    def audit_invocation(self, call_id: str) -> Dict[str, Any]:
        """追溯特定工具调用的能量消耗与审计日志"""
        raise NotImplementedError
