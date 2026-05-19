from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import json
import logging
import os
import re
from pathlib import Path

try:
    from nucleus.Z_Microkernel.facades import get_path_resolver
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
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-16_archetype_library_axiom.md
Layer: L3
Constraint: "[!!] RULE_MATRIX_COMPILER"
---
"""
# 📜 动态规则矩阵编译器 (Rule Matrix Compiler - RMC-01)
# 职责: 提取所有宪法与法则文档的元数据，生产动态化规则矩阵。

_log = logging.getLogger(__name__)


class RuleMatrixCompiler(BaseMembrane):
    def __init__(self, root_dir: str | os.PathLike[str] | None = None) -> None:
        super().__init__()
        self.root = Path(root_dir or os.environ.get("BOS_ROOT", os.getcwd()))
        self.rule_dirs = [
            self.root / "nucleus/Z-Core/L0-Genome/rules",
            self.root / "nucleus/Z-Core/L1-Intent/rules",
            self.root / "nucleus/Z-Core/L2-Law/rules",
            self.root / "nucleus/Z-Spore/dna",
        ]
        self.matrix = {
            "metadata": {
                "version": "1.0.0",
                "description": "Dynamic Rule Matrix for Pre/Post Audit",
            },
            "rules": [],
        }

    def compile(self) -> None:
        _log.info("📜 [RuleMatrix] 启动规则矩阵物理降维萃取...")
        for rule_dir in self.rule_dirs:
            if not rule_dir.exists():
                continue
            for md_file in rule_dir.rglob("*.md"):
                self._parse_rule_file(md_file)

        resolver = get_path_resolver()

        out_path = Path(resolver.resolve_config("core", "rule_matrix.json"))
        out_path.parent.mkdir(parents=True, exist_ok=True)

        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(self.matrix, f, ensure_ascii=False, indent=2)

        _log.info(f"✅ [RuleMatrix] 编译完成，萃取 {len(self.matrix['rules'])} 条核心法则。")
        _log.info(f"  └─ 存储坐标: {out_path.relative_to(self.root)}")

    def _parse_rule_file(self, md_file: Path) -> None:
        content = md_file.read_text(encoding="utf-8", errors="ignore")

        # 1. 提取 Frontmatter
        frontmatter = {}
        fm_match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
        if fm_match:
            for line in fm_match.group(1).split("\n"):
                if ":" in line:
                    k, v = line.split(":", 1)
                    frontmatter[k.strip()] = v.strip().strip("'\"")

        # 2. 提取形式化逻辑 ≝ 或 Constraint (增强匹配)
        formal_logic = []
        # 匹配代码块中的逻辑
        logic_matches = re.findall(r"```(?:logic|)\n(.*?)\n```", content, re.DOTALL)
        for m in logic_matches:
            if any(sym in m for sym in ["≝", "∀", "∃", "□", "◇", "Constraint:", "⊢", "⊣"]):
                formal_logic.append(m.strip())

        # 匹配行内的逻辑定义 (e.g., ID ≝ { ... })
        inline_logic = re.findall(r"^([A-Z0-9_]+)\s*≝\s*\{.*?\}", content, re.MULTILINE)
        for il in inline_logic:
            formal_logic.append(il)

        # 3. 提取约束矩阵表格
        constraints = []
        table_rows = re.findall(r"\|(.*?)\|(.*?)\|(.*?)\|", content)
        for row in table_rows:
            col1, col2, col3 = (c.strip() for c in row)
            if "标识" in col1 or "---" in col1 or "Level" in col3:
                continue
            if any(sym in col1 for sym in ["[!!]", "[!]", "[-]", "TL"]):
                constraints.append(
                    {
                        "level": col1.replace("**", ""),
                        "description": col2.replace("**", ""),
                        "enforcement": col3,
                    }
                )

        if frontmatter or formal_logic or constraints:
            # 自动推断类别
            rel_path = str(md_file.relative_to(self.root))
            category = "GOVERNANCE"
            if "Z-Spore/dna" in rel_path:
                category = "AXIOM"
            elif "L0-Genome" in rel_path:
                category = "GENOME"
            elif "L1-Intent" in rel_path:
                category = "INTENT"
            elif "L2-Law" in rel_path:
                category = "LAW"

            rule_entry = {
                "id": md_file.stem,
                "path": rel_path,
                "category": category,
                "layer": frontmatter.get("Layer", "Unknown"),
                "class": frontmatter.get("Class", frontmatter.get("Type", "Rule")),
                "tags": frontmatter.get("Tags", []),
                "formal_logic": "\n".join(formal_logic) if formal_logic else None,
                "constraints": constraints,
            }
            self.matrix["rules"].append(rule_entry)


if __name__ == "__main__":
    compiler = RuleMatrixCompiler()
    compiler.compile()
