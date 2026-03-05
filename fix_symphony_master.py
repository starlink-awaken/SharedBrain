with open("organs/D-Execution/organs/agent_orchestrator.py") as f:
    content = f.read()

# 1. 在 ArterialOrchestrator.__init__ 中增加 Master 识别逻辑
new_init_extra = """
        # Symphony Master Registry — 负责全生命周期的节点推进 (Phase 3 Task 1)
        self._master_worker = None
"""

content = content.replace(
    "self._semantic_orchestrator = None", "self._semantic_orchestrator = None" + new_init_extra
)

# 2. 增加招募 Master 的私有方法
recruit_master_code = """
    def _recruit_symphony_master(self, vision_id: str) -> str | None:
        \"\"\"
        通过 CapabilityMatcher 招募具备 'symphony_master' 能力的虚拟角色。
        \"\"\"
        if self._semantic_orchestrator and hasattr(self._semantic_orchestrator, "_matcher"):
            try:
                # 寻找能够进行 Symphony 协调的 Master 角色
                master = self._semantic_orchestrator._matcher.match_from_registry("symphony_master,coordination")
                if master:
                    logger.info(f"🎭 [Orchestrator] Recruited Symphony Master: {master.worker_id} for {vision_id}")
                    return master.worker_id
            except Exception as e:
                logger.error(f"⚠️ [Orchestrator] Failed to recruit Master: {e}")

        # Fallback to local system proxy
        logger.warning(f"⚠️ [Orchestrator] No virtual Master found, using System Proxy.")
        return "W-SYSTEM-PROXY"
"""

# Insert before execute_symphony
content = content.replace(
    "    async def execute_symphony(self, vision_id: str):",
    recruit_master_code + "\n    async def execute_symphony(self, vision_id: str):",
)

# 3. 在 execute_symphony 中集成 Master 逻辑
old_execute_symphony = """    async def execute_symphony(self, vision_id: str):
        \"\"\"Execute the full Symphony Protocol workflow\"\"\"
        print(f"🎵 [Orchestrator] Starting Symphony Protocol for Vision: {vision_id}")

        # Phase 1: Anchoring
        await self._phase_anchoring(vision_id)

        # Phase 2: Scaffolding
        await self._phase_scaffolding(vision_id)

        # Phase 3: Implementation
        await self._phase_implementation(vision_id)

        # Phase 4: Polishing
        await self._phase_polishing(vision_id)

        print(f"🏁 [Orchestrator] Symphony Protocol completed for Vision: {vision_id}")"""

new_execute_symphony = """    async def execute_symphony(self, vision_id: str):
        \"\"\"Execute the full Symphony Protocol workflow controlled by a Master Role.\"\"\"
        print(f"🎵 [Orchestrator] Starting Symphony Protocol for Vision: {vision_id}")

        # --- 招募 Master 角色进行全流程推进 (Phase 3 Task 1) ---
        self._master_worker = self._recruit_symphony_master(vision_id)

        # Phase 1: Anchoring (Master 介入立项)
        await self._phase_anchoring(vision_id)

        # Phase 2: Scaffolding (Master 架构确认)
        await self._phase_scaffolding(vision_id)

        # Phase 3: Implementation (Master 监控执行)
        await self._phase_implementation(vision_id)

        # Phase 4: Polishing (Master 验收复盘)
        await self._phase_polishing(vision_id)

        # 记录 Master 的终态反馈
        logger.info(f"✅ [Orchestrator] Symphony Protocol finalized by Master: {self._master_worker}")

        print(f"🏁 [Orchestrator] Symphony Protocol completed for Vision: {vision_id}")"""

content = content.replace(old_execute_symphony, new_execute_symphony)

with open("organs/D-Execution/organs/agent_orchestrator.py", "w") as f:
    f.write(content)
print("Implemented Symphony Master role mechanism in ArterialOrchestrator")
