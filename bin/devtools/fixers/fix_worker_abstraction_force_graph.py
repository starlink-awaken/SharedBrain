with open("organs/D-Execution/organs/worker_abstraction.py") as f:
    lines = f.readlines()

# Find the end of WorkerAbstract class or just before to_dict
new_methods = [
    "\n",
    "    def _get_fact_graph(self):\n",
    '        """获取事实图谱单例 (Phase 3 Task 2)"""\n',
    "        try:\n",
    "            import os\n",
    "            import sys\n",
    '            root = os.environ.get("BOS_ROOT", os.getcwd())\n',
    '            memory_path = os.path.join(root, "organs/D-Memory/organs")\n',
    "            if memory_path not in sys.path:\n",
    "                sys.path.insert(0, memory_path)\n",
    "            from fact_graph import Graph\n",
    "            return Graph\n",
    "        except ImportError:\n",
    "            return None\n",
    "\n",
    "    def commit_artifact(self, task_id: str, name: str, content: any):\n",
    '        """强制：将中间产物写入事实图谱"""\n',
    "        graph = self._get_fact_graph()\n",
    "        if graph:\n",
    "            return graph.record_artifact(task_id, name, content, self.worker_id)\n",
    "        return None\n",
    "\n",
    "    def commit_experience(self, task_id: str, experience: str, tags: list[str] = None):\n",
    '        """强制：将执行经验写入事实图谱"""\n',
    "        graph = self._get_fact_graph()\n",
    "        if graph:\n",
    "            return graph.record_experience(self.worker_id, task_id, experience, tags)\n",
    "        return None\n",
    "\n",
    "    def commit_error(self, task_id: str, error_msg: str):\n",
    '        """强制：将错误信息写入事实图谱"""\n',
    "        graph = self._get_fact_graph()\n",
    "        if graph:\n",
    "            return graph.record_error(task_id, error_msg, self.worker_id)\n",
    "        return None\n",
]

# Insert before to_dict method of WorkerAbstract
for i, line in enumerate(lines):
    if "def to_dict(self) -> dict:" in line and i > 130:  # Ensure it's the one in WorkerAbstract
        lines[i:i] = new_methods
        break

with open("organs/D-Execution/organs/worker_abstraction.py", "w") as f:
    f.writelines(lines)
print("Correctly updated WorkerAbstract")
