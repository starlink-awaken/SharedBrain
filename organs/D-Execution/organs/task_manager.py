"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import importlib
import json
import logging
import os
import time

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
Layer: L4
---
"""
# 📋 任务管理器 (Task Manager)
# 目的: 管理任务的创建、变更和生命周期，实现任务的物理化追踪

_log = logging.getLogger(__name__)
_log = logging.getLogger(__name__)



class TaskManager(BaseMembrane):
    """[!!] B-OS 任务载体与生命周期管理器 (Task Carrier)"""

    def __init__(self, root="{{BOS_ROOT}}/"):
        super().__init__(metadata_path="organs/D-Execution/organs/task_manager.py")
        config = importlib.import_module("nucleus.Z_Spore.engine.env_resolver").Config
        self.registry_path = os.path.join(root, str(config.resolve("TASK_REGISTRY")))
        self._init_registry()

    def _init_registry(self):
        os.makedirs(os.path.dirname(self.registry_path), exist_ok=True)
        if not os.path.exists(self.registry_path):
            with open(self.registry_path, "w", encoding="utf-8") as f:
                json.dump({"active_tasks": {}, "archived_tasks": []}, f, indent=4)

    def create_task(self, task_name, intent, assigned_to="@Prime"):
        """[!] 物理生成一个新任务"""
        with open(self.registry_path, encoding="utf-8") as f:
            reg = json.load(f)

        task_id = f"TASK_{int(time.time())}"
        reg["active_tasks"][task_id] = {
            "name": task_name,
            "intent": intent,
            "status": "IN_PROGRESS",
            "assigned_to": assigned_to,
            "created_at": time.time(),
            "commits": [],
            "reflection": None,
        }

        with open(self.registry_path, "w", encoding="utf-8") as f:
            json.dump(reg, f, indent=4)

        _log.info("📋 [Task Manager] 任务已创建: {task_id} - {task_name}")
        return task_id

    def commit_task_change(self, task_id, causality_id, description):
        """[!!] 记录任务的一次重大变更 (对应 Rule-E 的提交要求)"""
        with open(self.registry_path, encoding="utf-8") as f:
            reg = json.load(f)

        if task_id in reg["active_tasks"]:
            reg["active_tasks"][task_id]["commits"].append(
                {"causality_id": causality_id, "description": description, "timestamp": time.time()}
            )
            with open(self.registry_path, "w", encoding="utf-8") as f:
                json.dump(reg, f, indent=4)
            _log.info("✅ [Task Manager] 任务 {task_id} 追加 Commit: {description}")
            return True
        return False

    def finish_and_reflect(self, task_id, reflection_summary, next_iteration_proposal):
        """[!!] 闭环任务并强制复盘 (Rule-E)"""
        with open(self.registry_path, encoding="utf-8") as f:
            reg = json.load(f)

        if task_id in reg["active_tasks"]:
            task = reg["active_tasks"].pop(task_id)
            task["status"] = "DONE"
            task["reflection"] = {
                "summary": reflection_summary,
                "proposal": next_iteration_proposal,
                "timestamp": time.time(),
            }
            reg["archived_tasks"].append(task)

            self._prune_context_if_needed(reg["archived_tasks"])

            with open(self.registry_path, "w", encoding="utf-8") as f:
                json.dump(reg, f, indent=4)

            _log.info("🧠 [Task Manager] 任务 {task_id} 已闭环。")
            _log.info("   复盘结论: {reflection_summary}")
            _log.info("   迭代建议: {next_iteration_proposal}")

            # [!!] 触发复盘引擎
            try:
                RE = importlib.import_module("organs.D_Immunity.organs.reflection_engine").RE
                RE.process_reflection(task_id, reflection_summary, next_iteration_proposal)
            except (ImportError, AttributeError):
                _log.debug("[TaskManager] reflection_engine unavailable, skipping reflection")

            return True
        return False

    def _prune_context_if_needed(self, archived_tasks):
        """[!!] 真实执行上下文裁剪 (Rule-R)"""
        max_archive = 100
        keep_recent = 50
        if len(archived_tasks) > max_archive:
            pruned = len(archived_tasks) - keep_recent
            archived_tasks[:] = archived_tasks[-keep_recent:]
            _log.info(
                "✂️ [Task Manager] 执行上下文裁剪，移除了 %s 个旧任务记录以释放资源。",
                pruned,
            )


try:
    TM = TaskManager()
except (OSError, ValueError, Exception):  # noqa: BLE001
    TM = None
