#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Summary: Automated API documentation generator for SharedBrain B-OS.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Docs Generator ≡ Generator
# 内涵 ≝ {Docs, Generator}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, DocsGenerator)}
# 功能 ⊢ {Docs_Generator, Init_Docs, Validate_Generator}
# =============================================================================


import re
from pathlib import Path


def generate_uri_reference():
    """遍历所有 AGENTS.md，提取路由表并生成 BOS_URI_REFERENCE.md。"""
    project_root = Path(__file__).resolve().parents[1]
    output_file = project_root / "docs" / "BOS_URI_REFERENCE.md"

    docs = [
        "# 🌌 SharedBrain B-OS: 全域 URI 资源索引",
        "",
        "本文件由 `bin/docs_generator.py` 自动生成。它汇总了系统中所有器官暴露的 BOS-URI 接口。",
        "",
    ]

    # 查找所有 AGENTS.md
    for md_path in sorted(project_root.rglob("AGENTS.md")):
        rel_path = md_path.relative_to(project_root)
        content = md_path.read_text()

        # 提取域名
        domain_match = re.search(r"Domain: (D-\w+)", content)
        domain = domain_match.group(1) if domain_match else str(md_path.parent.name)

        # 查找路由表章节
        if "## 📁 路由表" in content:
            docs.append(f"## 🏗️ Domain: {domain}")
            docs.append(f"*Source: [{rel_path}](../{rel_path})*")
            docs.append("")

            # 提取表格部分
            lines = content.splitlines()
            in_table = False
            for line in lines:
                if "## 📁 路由表" in line:
                    in_table = True
                    continue
                if in_table:
                    if line.startswith("|"):
                        docs.append(line)
                    elif line.strip() == "" and len(docs) > 0 and docs[-1].startswith("|"):
                        in_table = False
                        docs.append("")
            docs.append("")

    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text("\n".join(docs))
    print(f"✅ Generated URI Reference at: {output_file}")


if __name__ == "__main__":
    generate_uri_reference()
