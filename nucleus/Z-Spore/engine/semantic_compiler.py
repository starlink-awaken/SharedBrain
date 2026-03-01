"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Constraint: "[!!] SEMANTIC_COMPILER_READY"
---
"""
# 📑 语义编译器 (Semantic Compiler - SC-01)
# 职责: 将 Workspace 中的 Markdown 文档与 Python 代码编译为形式化的 .hifi 图谱语言。

import os
import json
import re
from pathlib import Path
from typing import Dict, Any, List

class SemanticCompiler:
    def __init__(self, root_path: str = "."):
        self.root = Path(root_path)
        self.graph = {
            "version": "1.0.0",
            "nodes": [],
            "edges": []
        }

    def compile_workspace(self) -> Dict[str, Any]:
        """全量扫描并生成 Hifi 图谱"""
        print("📑 [Compiler] 正在编译全域语义图谱...")
        
        # 1. 扫描 Nucleus (灵魂与规则)
        self._scan_dir(self.root / "nucleus", layer="L0-L2")
        
        # 2. 扫描 Organs (功能与执行)
        self._scan_dir(self.root / "organs", layer="L3-L4")
        
        # 3. 存储图谱
        output_path = self.root / "support/docs/full_system.hifi.json"
        os.makedirs(output_path.parent, exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.graph, f, ensure_ascii=False, indent=4)
            
        print(f"✅ [Compiler] 编译完成。图谱已落盘: {output_path}")
        return self.graph

    def _scan_dir(self, path: Path, layer: str):
        if not path.exists(): return
        
        for p in path.rglob("*"):
            if p.is_file() and p.suffix in ['.md', '.py']:
                node = self._extract_metadata(p, layer)
                self.graph["nodes"].append(node)
                
                # 建立父子边
                self.graph["edges"].append({
                    "from": str(path.relative_to(self.root)),
                    "to": str(p.relative_to(self.root)),
                    "type": "CONTAINS"
                })

    def _extract_metadata(self, p: Path, layer: str) -> Dict[str, Any]:
        content = p.read_text(errors='ignore')
        summary = ""
        
        # 提取 AX10 摘要
        match = re.search(r"Summary:\s*'(.*?)'", content)
        if match: summary = match.group(1)
        elif p.suffix == '.md':
            # 取第一行作为摘要
            lines = content.splitlines()
            summary = lines[0] if lines else ""

        return {
            "path": str(p.relative_to(self.root)),
            "type": "File",
            "layer": layer,
            "summary": summary,
            "dependencies": self._extract_imports(content) if p.suffix == '.py' else []
        }

    def _extract_imports(self, content: str) -> List[str]:
        imports = re.findall(r"^from\s+([\w\.]+)\s+import", content, re.M)
        imports += re.findall(r"^import\s+([\w\.]+)", content, re.M)
        return list(set(imports))

if __name__ == "__main__":
    compiler = SemanticCompiler()
    compiler.compile_workspace()
