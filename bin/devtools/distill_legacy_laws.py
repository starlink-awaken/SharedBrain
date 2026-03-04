#!/usr/bin/env python3
import os
import re
from pathlib import Path

LEGACY_DIR = ".trash/legacy_laws"
DISTILLED_DIR = "nucleus/Z-Core/L2-Law/distilled"

MAPPING_ORDER = [
    ("system_evolution_protocol.md", ["genesis", "evolution", "mutation", "dna", "archetype", "gene", "phagocytosis", "reborn", "lifecycle", "amendment", "ratification", "blueprint", "creation"]),
    ("metabolic_integrity_protocol.md", ["economy", "eu", "ledger", "metabolic", "energy", "tax", "consume", "starvation", "ecu", "budget", "billing", "nectar"]),
    ("immune_defense_protocol.md", ["immunity", "audit", "security", "sandbox", "rbac", "threat", "incident", "intercept", "guard", "allowlist", "blocklist", "inquisition"]),
    ("holographic_memory_protocol.md", ["memory", "persistence", "session", "storage", "index", "retention", "forgetting", "archive", "backup", "restore", "terminology", "lexicon", "dictionary"]),
    ("symphony_collective_protocol.md", ["execution", "agent", "orchestrator", "symphony", "tool", "worker", "s-cpu", "task", "orchestrate", "handshake"])
]

def distill():
    legacy_files = list(Path(LEGACY_DIR).glob("*.md"))
    content_map = {k[0]: [] for k in MAPPING_ORDER}
    
    print(f"🔍 扫描 {len(legacy_files)} 个旧法律文件...")
    
    for file_path in legacy_files:
        name = file_path.name.lower()
        content = file_path.read_text(encoding="utf-8")
        assigned = False
        
        content_lower = content.lower()[:1500] 
        
        for protocol, keywords in MAPPING_ORDER:
            if any(kw in name for kw in keywords) or any(kw in content_lower for kw in keywords):
                # 提取完整的正文内容（去除 YAML frontmatter）
                content_body = content
                frontmatter_match = re.search(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL | re.MULTILINE)
                if frontmatter_match:
                    content_body = content[frontmatter_match.end():].strip()
                
                # 清洗无意义的形式化占位符 (e.g., "Something ≝ { ... }")
                content_body = re.sub(r"^[A-Za-z0-9_]+\s*≝\s*\{\s*\.\.\.\s*\}\s*$", "", content_body, flags=re.MULTILINE)
                # 清洗空的代码块 ```\n\n```
                content_body = re.sub(r"```[a-z]*\s*\n\s*```", "", content_body)
                
                # 建立一个清晰的子标题
                header = f"### 源自: {file_path.name}\n"
                
                # 直接添加完整正文
                content_map[protocol].append(header + content_body.strip() + "\n\n---\n")
                assigned = True
                break
        
        if not assigned:
            # 默认归入交响乐协议，同样保留完整内容并清洗
            content_body = content
            frontmatter_match = re.search(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL | re.MULTILINE)
            if frontmatter_match:
                content_body = content[frontmatter_match.end():].strip()
                
            content_body = re.sub(r"^[A-Za-z0-9_]+\s*≝\s*\{\s*\.\.\.\s*\}\s*$", "", content_body, flags=re.MULTILINE)
            content_body = re.sub(r"```[a-z]*\s*\n\s*```", "", content_body)
            
            content_map["symphony_collective_protocol.md"].append(f"### [未分类/通用] 源自: {file_path.name}\n{content_body.strip()}\n\n---\n")

    # 写入目标文件
    for protocol, fragments in content_map.items():
        target_path = Path(DISTILLED_DIR) / protocol
        current_content = target_path.read_text(encoding="utf-8") if target_path.exists() else f"# {protocol.replace('_', ' ').title()}\n"
        
        new_content = current_content + "\n## 蒸馏条文 (Distilled Clauses)\n\n" + "".join(fragments)
        target_path.write_text(new_content, encoding="utf-8")
        print(f"✅ 已填充 {protocol} (共 {len(fragments)} 条原始法律)")

if __name__ == "__main__":
    distill()
