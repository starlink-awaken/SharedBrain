with open("organs/D-Execution/organs/semantic_orchestrator.py") as f:
    content = f.read()

# We need to enhance the decompose() method or create a new decompose_vision_particle() method
# to orchestrate VisionParticle via IntentDigestor + CapabilityMatcher

new_method = """    def decompose_vision_particle(self, vision_particle: Any) -> list[Any]:
        \"\"\"
        将 VisionParticle 自动展开为分形的 Symphony 任务流并利用 CapabilityMatcher 招募虚拟角色。
        Args:
            vision_particle: VisionParticle 实例
        Returns:
            list[IntentParticle]: 完成任务拆解与角色分配后的子意图粒子列表
        \"\"\"
        try:
            from intent_digestor import IntentDigestor
            digestor = IntentDigestor(db_path=self.db_path)

            # 1. 使用 D-Logos 的元演化能力（已集成在 IntentDigestor 中）进行分形拆解
            sub_particles = digestor.digest(vision_particle, use_llm=True)

            # 2. 动态分化和招募虚拟角色 (Role 分化)
            for p in sub_particles:
                try:
                    # 将 required_capabilities 转为字符串提示，或者直接利用列表匹配
                    caps_hint = ",".join(p.required_capabilities) if p.required_capabilities else "general"
                    worker = self._matcher.match_from_registry(caps_hint)

                    if worker:
                        p.assigned_worker = worker.worker_id
                        p.assigned_role = worker.capabilities[0] if worker.capabilities else None
                        logger.info(f"[SemanticOrchestrator] Assigned {worker.worker_id} to particle {p.id}")
                    else:
                        p.assigned_worker = "PENDING_ASSIGNMENT"
                        logger.warning(f"[SemanticOrchestrator] No suitable worker for {p.id} ({caps_hint})")
                except Exception as e:
                    logger.error(f"[SemanticOrchestrator] Capability matching failed for {p.id}: {e}")

            return sub_particles
        except Exception as e:
            logger.error(f"[SemanticOrchestrator] Failed to decompose vision particle: {e}")
            return []
"""

if "def decompose_vision_particle" not in content:
    # insert before Legacy compatibility shim
    content = content.replace(
        "    # ── Legacy compatibility shim", new_method + "\n    # ── Legacy compatibility shim"
    )
    with open("organs/D-Execution/organs/semantic_orchestrator.py", "w") as f:
        f.write(content)
    print("Added decompose_vision_particle")
