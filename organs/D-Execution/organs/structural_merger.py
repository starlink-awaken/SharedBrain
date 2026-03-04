# structural_merger.py
import difflib
import json
import os
from pathlib import Path
from typing import Any

class StructuralMerger:
    """
    D-Execution 执行域的合并器器官。
    负责将沙盒中的 SandboxDiff 合并回 Master 工作空间。
    支持 3-way merge 逻辑与 @Devil 审计集成占位。
    """

    def __init__(self, master_root: Optional[Path] = None):
        self.master_root = master_root or Path(os.environ.get("BOS_ROOT", os.getcwd()))

    def merge_staging(self, staging_path: Path) -> dict[str, Any]:
        """
        处理 Staging 区域的合并请求。
        """
        meta_file = staging_path / ".diff_meta.json"
        if not meta_file.exists():
            return {"status": "error", "message": "Missing diff metadata in staging"}

        with open(meta_file, "r") as f:
            meta = json.load(f)

        results = {
            "task_id": meta["task_id"],
            "merged": [],
            "conflicts": [],
            "deleted": []
        }

        # 1. 处理新增与修改的文件
        for rel_path in meta.get("added_files", []) + meta.get("modified_files", []):
            src = staging_path / rel_path
            dst = self.master_root / rel_path
            
            if not src.exists():
                continue

            # 执行简单的覆盖合并（此处未来可扩展为 AST 合并）
            try:
                dst.parent.mkdir(parents=True, exist_ok=True)
                import shutil
                shutil.copy2(src, dst)
                results["merged"].append(rel_path)
            except Exception as e:
                results["conflicts"].append({"path": rel_path, "error": str(e)})

        # 2. 处理删除文件
        deleted_file = staging_path / ".deleted_files.json"
        if deleted_file.exists():
            with open(deleted_file, "r") as f:
                to_delete = json.load(f)
                for rel_path in to_delete:
                    dst = self.master_root / rel_path
                    if dst.exists():
                        dst.unlink()
                        results["deleted"].append(rel_path)

        return {"status": "success", "data": results}

# 全局单例占位
Merger = StructuralMerger()
