with open("organs/D-Memory/organs/fact_graph.py") as f:
    content = f.read()

async_contract_code = """
    # --- 异步通信契约 (Phase 3 Task 2) ---

    def record_artifact(self, task_id: str, artifact_name: str, artifact_content: Any, worker_id: str = "system") -> str:
        \"\"\"记录中间产物到事实图谱\"\"\"
        metadata = {
            "worker_id": worker_id,
            "type": "artifact",
            "artifact_name": artifact_name,
            "content_summary": str(artifact_content)[:100] if artifact_content else ""
        }
        # (task_id) --[produces]--> (artifact_id)
        artifact_id = f"ART-{uuid.uuid4().hex[:8].upper()}"
        self.add_fact(task_id, "produces", artifact_id, metadata)

        # 记录产物详情 (artifact_id) --[is]--> (content)
        self.add_fact(artifact_id, "is", str(artifact_content), {"task_id": task_id})

        return artifact_id

    def record_experience(self, worker_id: str, task_id: str, experience: str, tags: list[str] = None) -> str:
        \"\"\"记录执行经验到事实图谱\"\"\"
        metadata = {
            "task_id": task_id,
            "type": "experience",
            "tags": tags or []
        }
        # (worker_id) --[learned]--> (experience_id)
        exp_id = f"EXP-{uuid.uuid4().hex[:8].upper()}"
        self.add_fact(worker_id, "learned", exp_id, metadata)

        # 记录经验内容
        self.add_fact(exp_id, "description", experience, {"worker_id": worker_id})

        return exp_id

    def record_error(self, task_id: str, error_msg: str, worker_id: str = "system") -> str:
        \"\"\"记录错误信息到事实图谱\"\"\"
        metadata = {
            "worker_id": worker_id,
            "type": "error"
        }
        # (task_id) --[failed_with]--> (error_id)
        err_id = f"ERR-{uuid.uuid4().hex[:8].upper()}"
        self.add_fact(task_id, "failed_with", err_id, metadata)

        # 记录错误详情
        self.add_fact(err_id, "message", error_msg, {"task_id": task_id})

        return err_id
"""

if "def record_artifact" not in content:
    # Append before the last few lines or at the end of class
    # The class usually ends before the global instance creation
    insertion_point = content.find("# 全局单例")
    if insertion_point != -1:
        new_content = (
            content[:insertion_point] + async_contract_code + "\n" + content[insertion_point:]
        )
        with open("organs/D-Memory/organs/fact_graph.py", "w") as f:
            f.write(new_content)
        print("Updated FactGraph successfully")
    else:
        print("Could not find insertion point")
else:
    print("Already updated")
