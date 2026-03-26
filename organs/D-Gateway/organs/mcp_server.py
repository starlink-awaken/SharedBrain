"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'BosMcpServer: Exposes B-OS capabilities via Model Context Protocol.'
---
"""

from __future__ import annotations

import logging
from typing import Any, List, Dict

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from nucleus.Z_Core.L0_Genome.skill_loader import SkillLoader
from nucleus.Z_Microkernel.mesh.routing.uri_router import Router

_log = logging.getLogger(__name__)

class BosMcpServer(BaseMembrane):
    """
    [TRK-029] B-OS MCP 服务端
    将系统内部技能和器官能力转化为标准的 MCP Tools。
    """

    def __init__(self):
        super().__init__(metadata_path="organs/D-Gateway/organs/mcp_server.py")
        self.skill_loader = SkillLoader()

    async def list_tools(self) -> List[Any]:
        """
        列出所有作为 MCP Tool 暴露的能力。
        目前直接映射所有已加载的 Skills。
        """
        from dataclasses import dataclass
        
        @dataclass
        class McpTool:
            name: str
            description: str
            input_schema: Dict[str, Any]

        tools = []
        skills = self.skill_loader.list_skills()
        
        for skill in skills:
            for tool_def in skill.get("tools", []):
                tools.append(McpTool(
                    name=tool_def["name"],
                    description=tool_def.get("description", "B-OS Skill Tool"),
                    input_schema=tool_def.get("parameters", {"type": "object", "properties": {}})
                ))
        
        return tools

    async def handle_tool_call(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理 MCP 工具调用请求，转发至系统的 URIRouter。
        """
        _log.info("🔌 [MCP-Server] Handling tool call: %s", name)
        
        # 启发式路由：尝试寻找关联该工具名的 URI
        # 在实际 Phase 3 中，我们会使用 URIRouter.find_by_concept
        
        # 基础逻辑：假设工具名对应一个 bos:// 动作
        # 这里为了演示和 TDD，我们直接尝试调用
        # 真实场景需要更复杂的映射表
        
        uri = f"bos://ext/tool/{name}" # 示例伪 URI
        
        try:
            # 所有的工具调用必须经过安全审计 (SovereignShield)
            # 这里通过 Router 调用会自动触发底层膜验证
            result = await Router.call_async(uri, arguments)
            return result
        except Exception as e:
            _log.error("❌ [MCP-Server] Tool call failed: %s", e)
            return {"status": "error", "message": str(e)}
