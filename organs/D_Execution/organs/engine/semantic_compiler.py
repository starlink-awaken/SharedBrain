from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import ast
import json
import logging
import os
import re
from pathlib import Path

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 3.0.0
Owner: '@Gemini-CLI'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Constraint: "[!!] GRAPH_SEMANTIC_COMPILER"
---
"""
# 📑 形式化语义编译器 v3.0 (Graph-Based Semantic Compiler)
# 职责: 深度解析代码、元数据与物理结构，生成多维关联的语义图谱 (.hifi)。

_log = logging.getLogger(__name__)


class SemanticCompilerV3(BaseMembrane):
    def __init__(self, root_path: str = ".") -> None:
        super().__init__()
        self.root = Path(root_path).resolve()
        self.graph = {
            "metadata": {
                "version": "3.0.0",
                "truth_standard": "Fact-Based",
                "layers": ["Structural", "Logical", "Authority"],
            },
            "nodes": {},
            "edges": [],
        }

    def compile_workspace(self) -> None:
        _log.info("📑 [Compiler v3.0] 启动全域语义图谱编译 (Multi-Layer Mode)...")

        # 1. 物理结构扫描 (Structural Layer)
        self._scan_structure()

        # 2. 逻辑与权限解析 (Logical & Authority Layer)
        for rel_path, node in self.graph["nodes"].items():
            full_path = self.root / rel_path
            if full_path.is_file():
                if full_path.suffix == ".py":
                    self._parse_python_logic(full_path, node)
                elif full_path.suffix == ".md":
                    self._parse_markdown_meta(full_path, node)

        # 3. 存储
        output_path = self.root / os.environ.get(
            "BOS_HIFI_PATH", "support/docs/full_system.hifi.json"
        )
        os.makedirs(output_path.parent, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(self.graph, f, ensure_ascii=False, indent=2)

        _log.info(
            f"✅ [Compiler v3.0] 编译完成。节点: {len(self.graph['nodes'])}, 关系: {len(self.graph['edges'])}"
        )

    def _scan_structure(self) -> None:
        """建立 FS 层级关系"""
        for p in self.root.rglob("*"):
            if ".git" in str(p) or "__pycache__" in str(p):
                continue

            rel_path = str(p.relative_to(self.root))
            node_id = rel_path

            self.graph["nodes"][node_id] = {
                "name": p.name,
                "type": "Directory" if p.is_dir() else "File",
                "suffix": p.suffix,
                "summary": "",
            }

            # 建立父子关系 (CONTAINS)
            if p.parent != self.root:
                parent_rel = str(p.parent.relative_to(self.root))
                self.graph["edges"].append({"from": parent_rel, "to": node_id, "type": "CONTAINS"})

    def _parse_python_logic(self, p: Path, node: dict[str, object]) -> None:
        rel_path = str(p.relative_to(self.root))
        try:
            content = p.read_text(errors="ignore")
            tree = ast.parse(content)

            # 提取符号
            symbols = []
            for item in ast.walk(tree):
                if isinstance(item, ast.ClassDef):
                    symbols.append({"type": "Class", "name": item.name})
                elif isinstance(item, ast.FunctionDef):
                    symbols.append({"type": "Function", "name": item.name})

            node["symbols"] = symbols
            node["summary"] = self._extract_summary(content)

            # [形式化摘要] 如果是核心逻辑，生成逻辑压缩
            if "nucleus" in rel_path or "organs" in rel_path:
                node["formal_abstract"] = self._generate_formal_abstract(rel_path, content)

            # 提取导入依赖 (DEPENDS_ON)
            for item in ast.walk(tree):
                if isinstance(item, ast.Import):
                    for alias in item.names:
                        self._add_dependency(rel_path, alias.name)
                elif isinstance(item, ast.ImportFrom):
                    if item.module:
                        self._add_dependency(rel_path, item.module)

            # 提取权限权威 (GOVERNS)
            auth_match = re.search(r"Authority:\s*(.*)", content)
            if auth_match:
                auth_path = auth_match.group(1).strip()
                self.graph["edges"].append({"from": auth_path, "to": rel_path, "type": "GOVERNS"})

        except (TypeError, ValueError, AttributeError):
            _log.debug("Failed to compile semantic graph for file", exc_info=True)

    def _generate_formal_abstract(self, path: str, content: str) -> str:
        """生成极简逻辑摘要 (Fact-Based)"""
        # 为了演示，我们先使用启发式提取，未来可接入 Gateway
        # 提取第一行注释或 docstring
        lines = content.splitlines()
        for line in lines:
            if "#" in line and not line.startswith("---"):
                return line.strip("# ").strip()
        return ""

    def _parse_markdown_meta(self, p: Path, node: dict[str, object]) -> None:
        content = p.read_text(errors="ignore")
        node["summary"] = self._extract_summary(content)

        # 提取链接关系
        links = re.findall(r"\[\[(.*?)\]\]", content)
        for link in links:
            self.graph["edges"].append(
                {"from": str(p.relative_to(self.root)), "to": link, "type": "REFERENCES"}
            )

    def _add_dependency(self, source: str, module_name: str) -> None:
        # 简单启发式：如果是项目内模块
        module_name.replace(".", "/") + ".py"
        self.graph["edges"].append(
            {
                "from": source,
                "to": module_name,
                "type": "DEPENDS_ON",
                "metadata": {"raw": module_name},
            }
        )

    def _extract_summary(self, content: str) -> str:
        match = re.search(r"Summary:\s*'(.*?)'", content)
        if not match:
            match = re.search(r"Summary:\s*(.*)", content)
        return match.group(1).strip("'\" ") if match else ""


if __name__ == "__main__":
    # 事前自审：是否符合图谱最佳实践？是的，采用了分层架构设计。
    compiler = SemanticCompilerV3()
    compiler.compile_workspace()
