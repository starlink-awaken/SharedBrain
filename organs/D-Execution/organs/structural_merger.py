import ast
import json
import logging
import os
import shutil
from collections import OrderedDict
from pathlib import Path
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        from base_membrane import BaseMembrane


"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for structural_merger.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Structural Merger ≡ Module
# 内涵 ≝ {Structural, Merger}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, StructuralMerger)}
# 功能 ⊢ {Structural_Merger, Init_Structural, Validate_Merger}
# =============================================================================


# structural_merger.py
_log = logging.getLogger(__name__)

class StructuralMerger(BaseMembrane):
    """
    D-Execution 执行域的高级合并器器官 (v2.0)。
    支持基于 AST 的 Python 代码结构化合并。
    """

    def __init__(self, master_root: Path | None = None):
        super().__init__(metadata_path="organs/D-Execution/organs/structural_merger.py")
        self.master_root = master_root or Path(os.environ.get("BOS_ROOT", os.getcwd()))

    def merge_staging(self, staging_path: Path) -> dict[str, Any]:
        """处理 Staging 区域的合并请求，优先使用 AST 合并"""
        meta_file = staging_path / ".diff_meta.json"
        if not meta_file.exists():
            return {"status": "error", "message": "Missing diff metadata in staging"}

        with open(meta_file) as f:
            meta = json.load(f)

        results = {
            "task_id": meta.get("task_id", "unknown"),
            "merged": [],
            "conflicts": [],
            "skipped": [],
        }

        # 遍历 Staging 中的所有变更文件
        for rel_path_str in meta.get("added_files", []) + meta.get("modified_files", []):
            rel_path = Path(rel_path_str)
            src = staging_path / rel_path
            dst = self.master_root / rel_path

            _log.info(
                f"DEBUG: Processing {rel_path_str}, src exists: {src.exists()}, dst exists: {dst.exists()}"
            )
            if not src.exists():
                continue

            # 只有 Python 文件尝试 AST 合并
            if rel_path.suffix == ".py" and dst.exists():
                _log.info("DEBUG: Attempting AST merge for {dst}")
                merge_res = self._ast_merge(dst, src)
                if merge_res["success"]:
                    dst.write_text(merge_res["content"], encoding="utf-8")
                    results["merged"].append(rel_path_str)
                else:
                    results["conflicts"].append(
                        {"path": rel_path_str, "reason": merge_res["reason"]}
                    )
            else:
                # 非 Python 文件或新文件，直接覆盖（简单模式）
                _log.info("DEBUG: Direct copy merge for {dst}")
                try:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
                    results["merged"].append(rel_path_str)
                except OSError as e:
                    _log.error("%s: %s", type(e).__name__, e)
                    results["conflicts"].append({"path": rel_path_str, "error": str(e)})

        return {"status": "success", "data": results}

    def _ast_merge(self, base_file: Path, new_file: Path) -> dict[str, Any]:
        """
        执行基于 AST 的增量合并 (Union Strategy)。
        """
        try:
            base_content = base_file.read_text(encoding="utf-8")
            new_content = new_file.read_text(encoding="utf-8")

            base_tree = ast.parse(base_content)
            new_tree = ast.parse(new_content)

            # 获取 base 中的所有节点 ID 映射
            base_nodes = OrderedDict()
            other_nodes = []  # 存储 import 等非结构化节点

            for node in base_tree.body:
                if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                    base_nodes[self._node_id(node)] = node
                else:
                    other_nodes.append(node)

            # 获取 new 中的结构化节点
            for node in new_tree.body:
                if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                    nid = self._node_id(node)
                    # 只有当新节点的内容与 base 不同时才执行替换/增加
                    # 此处简化为直接覆盖/增加
                    base_nodes[nid] = node

            # 重新组装 final body
            base_tree.body = other_nodes + list(base_nodes.values())

            merged_code = ast.unparse(base_tree)
            return {"success": True, "content": merged_code}
        except (TypeError, ValueError, AttributeError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {"success": False, "reason": f"AST Merge Error: {str(e)}"}

    def _node_id(self, node: ast.AST) -> str:
        """生成节点的唯一标识（函数名/类名）"""
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            return f"{type(node).__name__}:{node.name}"
        return str(hash(ast.dump(node)))


# 全局单例
Merger = StructuralMerger()
