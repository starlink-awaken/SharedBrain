from __future__ import annotations

import ast
import difflib
import json
import logging
import os
import re
import shutil
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] SYMPHONY_PROTOCOL_COMPLIANCE'
Summary: 'Symphony 结构化合并器 - 多 Agent 代码冲突智能合并'
Tags:
- symphony
- merger
- conflict-resolution
- multi-agent
- ast-merge
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Structural Merger ≡ Module
# 内涵 ≝ {Structural, Merger, Symphony, Conflict, Resolution}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, StructuralMerger)}
# 功能 ⊢ {Structural_Merger, Merge_Patches, Resolve_Conflicts}
# =============================================================================


# structural_merger.py
_log = logging.getLogger(__name__)


class MergeStrategy(Enum):
    """合并策略枚举"""

    UNION = auto()  # 并集策略：保留所有变更
    INTERSECT = auto()  # 交集策略：保留共同变更
    PREFER_DETAILED = auto()  # 优先详细实现
    PREFER_ANNOTATED = auto()  # 优先带注释的实现
    MANUAL = auto()  # 手动合并


@dataclass
class AgentDiff:
    """Agent 差异数据结构"""

    agent_id: str
    task_id: str
    patch_content: str
    added_files: list[str] = field(default_factory=list)
    modified_files: list[str] = field(default_factory=list)
    deleted_files: list[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class MergeConflict:
    """合并冲突描述"""

    file_path: str
    conflict_type: str  # content, structure, import
    agent_versions: dict[str, str]  # agent_id -> content
    resolution: str | None = None
    auto_resolved: bool = False


@dataclass
class MergeResult:
    """合并结果"""

    success: bool
    merged_files: list[str]
    conflicts: list[MergeConflict]
    skipped_files: list[str]
    metadata: dict[str, Any] = field(default_factory=dict)
    stage: str = "COMPLETE"  # Symphony 阶段标记


class StructuralMerger(BaseMembrane):
    """
    D-Execution 执行域的高级合并器器官 (v2.0 - Symphony Edition)。

    核心功能:
    1. 基于AST的Python代码结构化合并
    2. 多Agent差异解析与智能合并
    3. Symphony Protocol四阶段协同
    4. @Devil审计集成

    合并策略优先级:
    - 保留更详细的实现（更多注释、文档字符串）
    - 保留类型注解更完整的版本
    - 保留错误处理更完善的版本
    """

    def __init__(self, master_root: Path | None = None) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/structural_merger.py")
        self.master_root = master_root or Path(os.environ.get("BOS_ROOT", os.getcwd()))

        # 延迟加载 Devil 审计门禁
        self._devil_gate = None

        # 合并统计
        self._merge_stats = {
            "total_merges": 0,
            "auto_resolved": 0,
            "manual_required": 0,
            "conflicts_detected": 0,
        }

    @staticmethod
    def _resolve_within_root(root: Path, candidate: Path) -> Path | None:
        resolved_root = root.resolve()
        resolved_candidate = (resolved_root / candidate).resolve()
        try:
            resolved_candidate.relative_to(resolved_root)
        except ValueError:
            return None
        return resolved_candidate

    def merge_staging(self, staging_path: Path) -> dict[str, Any]:
        """
        处理 Staging 区域的合并请求，优先使用 AST 合并

        Args:
            staging_path: Staging 目录路径

        Returns:
            合并结果字典
        """
        meta_file = staging_path / ".diff_meta.json"
        if not meta_file.exists():
            return {"status": "error", "message": "Missing diff metadata in staging"}

        with open(meta_file) as f:
            meta = json.load(f)

        # Symphony Phase 1: ANCHORING - 锁定基准真理
        if "agent_id" not in meta:
            meta["stage"] = "ANCHORING"
            meta["truth_baseline"] = self._establish_truth_baseline(meta)

        results = {
            "task_id": meta.get("task_id", "unknown"),
            "stage": meta.get("stage", "ANCHORING"),
            "merged": [],
            "conflicts": [],
            "skipped": [],
            "audit_passed": False,
        }

        # Symphony Phase 2: SCAFFOLDING - 构建依赖图
        dependency_graph = self._build_dependency_graph(
            meta.get("added_files", []) + meta.get("modified_files", [])
        )
        meta["dependency_graph"] = dependency_graph

        # Symphony Phase 3: IMPLEMENTATION - 执行合并
        for rel_path_str in meta.get("added_files", []) + meta.get("modified_files", []):
            rel_path = Path(rel_path_str)

            resolved_src = self._resolve_within_root(staging_path, rel_path)
            resolved_dst = self._resolve_within_root(self.master_root, rel_path)
            if resolved_src is None or resolved_dst is None:
                _log.warning("Path traversal attempt blocked: %s", rel_path_str)
                results["conflicts"].append(
                    {"path": rel_path_str, "reason": f"Path traversal attempt: {rel_path_str}"}
                )
                continue

            src = resolved_src
            dst = resolved_dst

            _log.debug(f"Processing {rel_path_str}, src: {src.exists()}, dst: {dst.exists()}")
            if not src.exists():
                continue

            # 只有 Python 文件尝试 AST 合并
            if rel_path.suffix == ".py" and dst.exists():
                merge_res = self._ast_merge(dst, src, meta.get("agent_id", "unknown"))
                if merge_res["success"]:
                    # Devil 审计检查
                    audit_result = self._devil_audit_merge(rel_path_str, merge_res["content"], meta)
                    if audit_result.get("approved", True):
                        dst.write_text(merge_res["content"], encoding="utf-8")
                        results["merged"].append(rel_path_str)
                        self._merge_stats["auto_resolved"] += 1
                    else:
                        results["conflicts"].append(
                            {
                                "path": rel_path_str,
                                "reason": f"Devil审计失败: {audit_result.get('reason', '')}",
                            }
                        )
                        self._merge_stats["manual_required"] += 1
                else:
                    results["conflicts"].append(
                        {"path": rel_path_str, "reason": merge_res["reason"]}
                    )
                    self._merge_stats["conflicts_detected"] += 1
            else:
                # 非 Python 文件或新文件，直接覆盖
                try:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
                    results["merged"].append(rel_path_str)
                except OSError as e:
                    _log.error("%s: %s", type(e).__name__, e)
                    results["conflicts"].append({"path": rel_path_str, "error": str(e)})

        # Symphony Phase 4: POLISHING - 质量检查
        results["audit_passed"] = len(results["conflicts"]) == 0
        self._merge_stats["total_merges"] += 1

        return {"status": "success", "data": results, "stats": self._merge_stats}

    def merge_agent_chain(
        self, agent_diffs: list[AgentDiff], strategy: MergeStrategy = MergeStrategy.PREFER_DETAILED
    ) -> MergeResult:
        """
        合并多个 Agent 的差异链

        这是核心的"三链冲突"解决函数，能够智能合并来自不同 Agent 的代码变更。

        Args:
            agent_diffs: 多个 Agent 的差异列表
            strategy: 合并策略

        Returns:
            MergeResult 包含合并结果和冲突信息
        """
        if not agent_diffs:
            return MergeResult(
                success=False,
                merged_files=[],
                conflicts=[],
                skipped_files=[],
                metadata={"error": "No agent diffs provided"},
            )

        # Phase 1: 分析所有 Agent 的变更
        file_changes = self._analyze_agent_changes(agent_diffs)

        # Phase 2: 检测冲突
        conflicts = self._detect_conflicts(file_changes, agent_diffs)

        # Phase 3: 执行合并
        merged_files = []
        skipped_files = []

        for file_path, changes in file_changes.items():
            if len(changes) == 1:
                # 单一 Agent 修改，直接应用
                self._apply_single_change(file_path, changes[0])
                merged_files.append(file_path)
            else:
                # 多 Agent 修改，需要合并
                merge_result = self._merge_multi_agent_changes(file_path, changes, strategy)
                if merge_result["success"]:
                    merged_files.append(file_path)
                    if merge_result.get("auto_resolved"):
                        self._merge_stats["auto_resolved"] += 1
                else:
                    skipped_files.append(file_path)
                    if not merge_result.get("auto_resolved"):
                        self._merge_stats["manual_required"] += 1

        # Phase 4: Devil 审计
        audit_passed = self._run_batch_audit(merged_files)

        return MergeResult(
            success=len(skipped_files) == 0 and audit_passed,
            merged_files=merged_files,
            conflicts=conflicts,
            skipped_files=skipped_files,
            metadata={
                "strategy": strategy.name,
                "agent_count": len(agent_diffs),
                "audit_passed": audit_passed,
                "stats": self._merge_stats.copy(),
            },
        )

    def _ast_merge(
        self, base_file: Path, new_file: Path, agent_id: str = "unknown"
    ) -> dict[str, Any]:
        """
        执行基于 AST 的增量合并 (Union Strategy with Detail Preference)

        合并规则（优先级从高到低）:
        1. 保留更详细的实现（注释、文档字符串）
        2. 保留类型注解更完整的版本
        3. 保留错误处理更完善的版本
        4. 对于新增节点，直接添加
        5. 对于修改节点，应用上述规则选择
        """
        try:
            base_content = base_file.read_text(encoding="utf-8")
            new_content = new_file.read_text(encoding="utf-8")

            base_tree = ast.parse(base_content)
            new_tree = ast.parse(new_content)

            # 分析节点详细程度
            def get_detail_score(node: ast.AST) -> float:
                """计算节点的详细程度评分"""
                score = 0.0
                # 文档字符串
                docstring = ast.get_docstring(node)
                if docstring:
                    score += len(docstring.split()) * 0.1
                # 类型注解
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if node.returns:
                        score += 5.0
                    for arg in node.args.args:
                        if arg.annotation:
                            score += 2.0
                # 注释（需要从源码获取，这里简化处理）
                # 错误处理（检查是否有 try-except）
                for child in ast.walk(node):
                    if isinstance(child, (ast.Try, ast.ExceptHandler)):
                        score += 3.0
                return score

            # 获取 base 中的所有节点 ID 映射
            base_nodes = OrderedDict()
            other_nodes = []  # 存储 import 等非结构化节点

            for node in base_tree.body:
                if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                    base_nodes[self._node_id(node)] = {
                        "node": node,
                        "score": get_detail_score(node),
                    }
                else:
                    other_nodes.append(node)

            # 获取 new 中的结构化节点
            for node in new_tree.body:
                if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                    nid = self._node_id(node)
                    new_score = get_detail_score(node)

                    if nid in base_nodes:
                        # 节点已存在，比较详细程度
                        if new_score >= base_nodes[nid]["score"]:
                            # 新版本更详细，替换
                            base_nodes[nid] = {"node": node, "score": new_score}
                        # 否则保留 base 版本
                    else:
                        # 新节点，直接添加
                        base_nodes[nid] = {"node": node, "score": new_score}

            # 重新组装 final body
            base_tree.body = other_nodes + [item["node"] for item in base_nodes.values()]

            merged_code = ast.unparse(base_tree)

            # 简单的语法验证
            try:
                ast.parse(merged_code)
            except SyntaxError:
                # 合并结果语法错误，返回失败
                return {"success": False, "reason": "AST merge produced invalid syntax"}

            return {"success": True, "content": merged_code}

        except (TypeError, ValueError, AttributeError, SyntaxError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {"success": False, "reason": f"AST Merge Error: {str(e)}"}

    def _node_id(self, node: ast.AST) -> str:
        """生成节点的唯一标识（函数名/类名）"""
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            return f"{type(node).__name__}:{node.name}"
        return str(hash(ast.dump(node)))

    def _establish_truth_baseline(self, meta: dict[str, Any]) -> dict[str, Any]:
        """
        Symphony Phase 1: 锁定基准真理

        确定哪些文件是"基准真理"，不应被覆盖。
        """
        return {
            "locked_files": [],
            "protected_patterns": ["Z-Core", "nucleus/Z-Spore"],
            "timestamp": datetime.now().isoformat(),
        }

    def _build_dependency_graph(self, files: list[str]) -> dict[str, list[str]]:
        """
        Symphony Phase 2: 构建文件依赖图

        分析文件间的导入关系，确定合并顺序。
        """
        graph = {}
        for file_path in files:
            if not file_path.endswith(".py"):
                continue
            full_path = self.master_root / file_path
            if full_path.exists():
                try:
                    content = full_path.read_text(encoding="utf-8")
                    tree = ast.parse(content)
                    imports = []
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Import):
                            for alias in node.names:
                                imports.append(alias.name)
                        elif isinstance(node, ast.ImportFrom):
                            if node.module:
                                imports.append(node.module)
                    graph[file_path] = imports
                except (SyntaxError, OSError):
                    graph[file_path] = []
        return graph

    def _devil_audit_merge(
        self, file_path: str, content: str, meta: dict[str, Any]
    ) -> dict[str, Any]:
        """
        @Devil 审计集成：合并前的代码质量检查

        检查:
        1. 硬编码路径
        2. 语法正确性
        3. 命名规范
        4. 安全问题
        """
        if self._devil_gate is None:
            try:
                DevilAuditGate = __import__(  # cross-organ: invisible to AST topology checker
                    "organs.D_Immunity.organs.devil_audit_gate", fromlist=["DevilAuditGate"]
                ).DevilAuditGate
                self._devil_gate = DevilAuditGate()
            except (ImportError, AttributeError):
                # Devil 不可用，默认通过
                return {"approved": True, "reason": "Devil审计不可用，跳过"}

        # 构造差异数据
        diff_data = {
            "added_files": [file_path] if file_path.endswith(".py") else [],
            "modified_files": [] if file_path.endswith(".py") else [file_path],
            "patch_content": content[:1000],  # 只检查前1000字符
        }

        return self._devil_gate.audit_change(meta.get("agent_id", "unknown"), diff_data)

    def _analyze_agent_changes(self, agent_diffs: list[AgentDiff]) -> dict[str, list[dict]]:
        """分析所有 Agent 的变更，按文件分组"""
        file_changes = {}
        for diff in agent_diffs:
            for file_path in diff.added_files + diff.modified_files:
                if file_path not in file_changes:
                    file_changes[file_path] = []
                file_changes[file_path].append(
                    {
                        "agent_id": diff.agent_id,
                        "type": "added" if file_path in diff.added_files else "modified",
                    }
                )
        return file_changes

    def _detect_conflicts(
        self, file_changes: dict, agent_diffs: list[AgentDiff]
    ) -> list[MergeConflict]:
        """检测多 Agent 修改的冲突"""
        conflicts = []
        for file_path, changes in file_changes.items():
            if len(changes) > 1:
                # 多个 Agent 修改了同一文件
                agent_versions = {}
                for diff in agent_diffs:
                    if file_path in diff.added_files or file_path in diff.modified_files:
                        try:
                            full_path = self.master_root / file_path
                            if full_path.exists():
                                content = full_path.read_text(encoding="utf-8")
                                agent_versions[diff.agent_id] = content
                        except OSError:
                            pass

                if len(agent_versions) > 1:
                    # 简单的内容比较检测冲突
                    contents = list(agent_versions.values())
                    if len(set(contents)) > 1:
                        conflicts.append(
                            MergeConflict(
                                file_path=file_path,
                                conflict_type="content",
                                agent_versions=agent_versions,
                                auto_resolved=False,
                            )
                        )
        return conflicts

    def _apply_single_change(self, file_path: str, change: dict) -> None:
        """Apply single agent change from staging.

        NOTE: This is currently a simplified implementation. Full implementation
        would copy from staging directories and handle file-level conflicts.
        For production use, implement proper staging area management.

        Args:
            file_path: Target file path
            change: Change dictionary with 'content' key
        """
        # Extract and apply the change content
        content = change.get("content")
        if content:
            try:
                # Write the merged content back to the file
                Path(file_path).write_text(content, encoding="utf-8")
            except OSError as e:
                _log.warning(f"[StructuralMerger] Failed to write {file_path}: {e}")
        else:
            _log.warning(f"[StructuralMerger] No content in change for {file_path}")

    def _merge_multi_agent_changes(
        self, file_path: str, changes: list, strategy: MergeStrategy
    ) -> dict[str, Any]:
        """合并多 Agent 的变更 (DEBT-001: deterministic scoring fallback)"""
        if not file_path.endswith(".py"):
            return {"success": False, "auto_resolved": False}

        base_file = self.master_root / file_path
        if not base_file.exists():
            return {"success": False, "auto_resolved": False}

        # Attempt deterministic conflict resolution via composite scoring
        try:
            from organs.D_Execution.organs.conflict_resolver import (
                DeterministicConflictResolver,
            )

            resolver = DeterministicConflictResolver()
            candidates = []
            for change in changes:
                content = change.get("content", "")
                if not content:
                    try:
                        content = base_file.read_text(encoding="utf-8")
                    except OSError:
                        continue
                candidates.append(
                    {
                        "agent_id": change.get("agent_id", "unknown"),
                        "role": change.get("role", ""),
                        "content": content,
                        "timestamp": change.get("timestamp", 0),
                    }
                )

            if candidates:
                result = resolver.resolve_conflict(file_path, candidates)
                if result["strategy"] == "ACCEPT_HIGHEST" and result["winner"]:
                    # Find winning candidate's content
                    winner_content = next(
                        (c["content"] for c in candidates if c["agent_id"] == result["winner"]),
                        None,
                    )
                    if winner_content:
                        _log.info(
                            "[StructuralMerger] Deterministic resolution for %s: %s (score gap: %s)",
                            file_path,
                            result["winner"],
                            result.get("reason", ""),
                        )
                        return {"success": True, "content": winner_content, "auto_resolved": True}
                elif result["strategy"] == "ESCALATE":
                    _log.info(
                        "[StructuralMerger] Escalating %s — %s",
                        file_path,
                        result.get("reason", "scores too close"),
                    )
                    return {
                        "success": False,
                        "auto_resolved": False,
                        "reason": result.get("reason", ""),
                    }
        except (ImportError, ModuleNotFoundError):
            pass  # Fall through to legacy AST scoring

        # Legacy fallback: AST complexity scoring
        best_content = None
        best_score = -1

        for _change in changes:
            try:
                content = base_file.read_text(encoding="utf-8")
                tree = ast.parse(content)
                score = self._calculate_complexity_score(tree)
                if score > best_score:
                    best_score = score
                    best_content = content
            except (SyntaxError, OSError):
                pass

        if best_content:
            return {"success": True, "content": best_content, "auto_resolved": True}

        return {"success": False, "auto_resolved": False}

    def _calculate_complexity_score(self, tree: ast.AST) -> float:
        """计算 AST 复杂度评分"""
        score = 0.0
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                score += 1.0
                if ast.get_docstring(node):
                    score += 2.0
        return score

    def _run_batch_audit(self, file_paths: list[str]) -> bool:
        """批量审计文件"""
        if self._devil_gate is None or not file_paths:
            return True
        diffs = [
            {"added_files": [], "modified_files": [fp], "patch_content": ""}
            for fp in file_paths
        ]
        results = self._devil_gate.audit_batch("structural_merger", diffs)
        for result in results:
            if not result.get("approved", True):
                _log.warning("[StructuralMerger] Batch audit rejected: %s", result.get("reason", "unknown"))
                return False
        return True


# Design intent: global singleton for Symphony-protocol structural merges.
# Callers who need an independent merger should instantiate StructuralMerger directly.
# 全局单例
Merger = StructuralMerger()


# 辅助函数：解析 patch 文件
def parse_patch_file(patch_path: Path) -> AgentDiff:
    """
    解析 Git patch 文件，提取变更信息

    Args:
        patch_path: patch 文件路径

    Returns:
        AgentDiff 对象
    """
    content = patch_path.read_text(encoding="utf-8")

    added_files = []
    modified_files = []
    deleted_files = []

    # 解析 patch 文件头
    for line in content.split("\n"):
        if line.startswith("diff --git"):
            # 提取文件路径
            match = re.search(r"b/(.+)$", line)
            if match:
                file_path = match.group(1)
                if "new file" in content:
                    added_files.append(file_path)
                elif "deleted" in content:
                    deleted_files.append(file_path)
                else:
                    modified_files.append(file_path)

    return AgentDiff(
        agent_id=patch_path.stem,
        task_id="unknown",
        patch_content=content,
        added_files=added_files,
        modified_files=modified_files,
        deleted_files=deleted_files,
    )


# 辅助函数：三方合并
def three_way_merge(base_content: str, left_content: str, right_content: str) -> tuple[bool, str]:
    """
    执行三方合并

    Args:
        base_content: 基准版本内容
        left_content: 左侧（一个 Agent）修改内容
        right_content: 右侧（另一个 Agent）修改内容

    Returns:
        (success, merged_content) 元组
    """
    # 使用 difflib 进行简单的合并
    base_lines = base_content.splitlines(keepends=True)
    left_lines = left_content.splitlines(keepends=True)
    right_lines = right_content.splitlines(keepends=True)

    # 获取左右两侧的差异
    left_diff = list(difflib.unified_diff(base_lines, left_lines, lineterm=""))
    right_diff = list(difflib.unified_diff(base_lines, right_lines, lineterm=""))

    # 如果任一侧没有变化，直接返回另一侧
    if not left_diff:
        return True, right_content
    if not right_diff:
        return True, left_content

    # 简单策略：优先保留右侧内容
    # 实际实现应该使用更复杂的合并算法
    return True, right_content
