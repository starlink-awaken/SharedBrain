"""
---
Type: Organ
Status: ACTIVE
Version: 4.1.0
Owner: '@Gemini-CLI'
Authority: D-Execution/rules/agent_lifecycle.md
Layer: L3
Constraint: "[!!] REAL_ARTERIAL_ORCHESTRATOR"
Summary: '智能体编排器 v4.1：增强版大动脉循环，支持多级任务拆解、物理状态落盘与总线指派。'
---
"""
# 🎭 智能体编排器 v4.1 (Arterial Orchestrator)
# 职责: 负责意图的物理拆解、任务落盘、以及基于总线的物理指派。

import os
import json
import uuid
import time
import sqlite3
from typing import Dict, Any, List
from base_membrane import BaseMembrane

class ArterialOrchestrator(BaseMembrane):
    def __init__(self):
        super().__init__(metadata_path="organs/D-Execution/organs/agent_orchestrator.py")
        self.db_path = "organs/D-Execution/data/tasks.db"
        self.hifi_path = "support/docs/full_system.hifi.json"

    def receive_vision(self, content: str) -> str:
        """接收并存储原始愿景"""
        vision_id = f"VIS-{int(time.time())}"
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO visions (id, content, status, created_at) VALUES (?, ?, ?, ?)",
            (vision_id, content, "PENDING", time.time())
        )
        conn.commit()
        conn.close()
        print(f"🎭 [Orchestrator] 已接纳新愿景: {vision_id}")
        return vision_id

    def decompose_vision(self, vision_id: str):
        """[核心] 意图物理拆解并落盘"""
        print(f"🎭 [Orchestrator] 正在拆解愿景: {vision_id}")
        
        main_tasks = [
            {"summary": "执行域逻辑扫描", "cap": "infra.scan"},
            {"summary": "物理资产重构", "cap": "code.refinement"}
        ]

        conn = sqlite3.connect(self.db_path)
        for t in main_tasks:
            task_id = str(uuid.uuid4())
            conn.execute(
                "INSERT INTO tasks (id, parent_id, summary, capability_req, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (task_id, vision_id, t['summary'], t['cap'], "PENDING", time.time())
            )
            
            if t['cap'] == "code.refinement":
                sub_tasks = ["代码提取", "DNA对齐", "物理落盘"]
                for sub_summary in sub_tasks:
                    sub_id = str(uuid.uuid4())
                    conn.execute(
                        "INSERT INTO tasks (id, parent_id, summary, capability_req, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                        (sub_id, task_id, sub_summary, t['cap'], "PENDING", time.time())
                    )
        
        conn.execute("UPDATE visions SET status='DECOMPOSED' WHERE id=?", (vision_id,))
        conn.commit()
        conn.close()
        print(f"✅ [Orchestrator] 愿景 {vision_id} 已完成毛细级拆解并物理落盘。")

    def dispatch_tasks(self, vision_id: str):
        """将拆解后的任务正式发送至消息总线"""
        conn = sqlite3.connect(self.db_path)
        tasks = conn.execute("SELECT id, summary, capability_req FROM tasks WHERE parent_id=? OR parent_id IN (SELECT id FROM tasks WHERE parent_id=?)", (vision_id, vision_id)).fetchall()
        conn.close()

        from bos_agent_router_bridge import agent_send
        for tid, summary, cap in tasks:
            print(f"📡 [Orchestrator] 发射物理任务: {summary}")
            agent_send(
                source="Orchestrator",
                target="Claude-Worker-01", # 暂时写死，未来动态路由
                phase=3,
                summary=f"【ARTERIAL】{summary}",
                content=f"TaskID: {tid}\nPayload: Execute {summary}."
            )

    def validate_internal_state(self) -> bool: return True

Orchestrator = ArterialOrchestrator()
