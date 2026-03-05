#!/usr/bin/env python3
import re
from datetime import datetime
from pathlib import Path

LEGACY_DIR = ".trash/legacy_laws"
DISTILLED_DIR = "nucleus/Z-Core/L2-Law/distilled"

MAPPING_ORDER = [
    (
        "system_evolution_protocol.md",
        [
            "genesis",
            "evolution",
            "mutation",
            "dna",
            "archetype",
            "gene",
            "phagocytosis",
            "reborn",
            "lifecycle",
            "amendment",
            "ratification",
            "blueprint",
            "creation",
        ],
    ),
    (
        "metabolic_integrity_protocol.md",
        [
            "economy",
            "eu",
            "ledger",
            "metabolic",
            "energy",
            "tax",
            "consume",
            "starvation",
            "ecu",
            "budget",
            "billing",
            "nectar",
        ],
    ),
    (
        "immune_defense_protocol.md",
        [
            "immunity",
            "audit",
            "security",
            "sandbox",
            "rbac",
            "threat",
            "incident",
            "intercept",
            "guard",
            "allowlist",
            "blocklist",
            "inquisition",
        ],
    ),
    (
        "holographic_memory_protocol.md",
        [
            "memory",
            "persistence",
            "session",
            "storage",
            "index",
            "retention",
            "forgetting",
            "archive",
            "backup",
            "restore",
            "terminology",
            "lexicon",
            "dictionary",
        ],
    ),
    (
        "symphony_collective_protocol.md",
        [
            "execution",
            "agent",
            "orchestrator",
            "symphony",
            "tool",
            "worker",
            "s-cpu",
            "task",
            "orchestrate",
            "handshake",
        ],
    ),
]

FORMALISMS = {
    "system_evolution_protocol.md": "Evolution_Protocol ≝ {Mutation, Genesis, Phagocytosis, Ratification}",
    "metabolic_integrity_protocol.md": "Metabolic_Protocol ≝ {EU_Accounting, Taxation, Resource_Mapping, Starvation_Defense}",
    "immune_defense_protocol.md": "Immune_Protocol ≝ {Syscall_Audit, RBAC, Sandbox_Isolation, Threat_Mitigation}",
    "holographic_memory_protocol.md": "Memory_Protocol ≝ {State_Persistence, Context_Retention, Semantic_Index}",
    "symphony_collective_protocol.md": "Symphony_Protocol ≝ {Agent_Orchestration, Task_Execution, Tool_Invocation, Convergence}",
}


def generate_frontmatter(filename: str) -> str:
    title = filename.replace("_", " ").replace(".md", "").title()
    datetime.now().strftime("%Y-%m-%d")
    return f"""---
Type: Protocol
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Layer: L2-Law
Constraint: '[!!] OMNI_EVOLUTION_DISTILLED'
Summary: '{title} (Fully Distilled)'
Tags:
- distilled
- protocol
---
"""


def distill():
    legacy_files = list(Path(LEGACY_DIR).glob("*.md"))

    # Structure: protocol_file -> { "toc": [], "content": [] }
    content_map = {k[0]: {"toc": [], "content": []} for k in MAPPING_ORDER}

    print(f"🔍 扫描 {len(legacy_files)} 个旧法律文件...")

    for file_path in sorted(legacy_files):
        name = file_path.name
        content = file_path.read_text(encoding="utf-8")
        assigned = False
        content_lower = content.lower()[:1500]

        # 判断是否为 Heritage
        is_heritage = "-HER-" in name

        for protocol, keywords in MAPPING_ORDER:
            if any(kw in name.lower() for kw in keywords) or any(
                kw in content_lower for kw in keywords
            ):
                # 提取正文
                content_body = content
                frontmatter_match = re.search(
                    r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL | re.MULTILINE
                )
                if frontmatter_match:
                    content_body = content[frontmatter_match.end() :].strip()

                # 清洗无意义占位符
                content_body = re.sub(
                    r"^[A-Za-z0-9_]+\s*≝\s*\{\s*\.\.\.\s*\}\s*$",
                    "",
                    content_body,
                    flags=re.MULTILINE,
                )
                content_body = re.sub(r"```[a-z]*\s*\n\s*```", "", content_body)

                # 构建标注与标题
                her_badge = " ⚠️ [HERITAGE: 待重新消化]" if is_heritage else ""
                anchor = re.sub(r"[^a-zA-Z0-9_-]", "", name.lower())
                header = f"<a id='{anchor}'></a>\n### 源自: {name}{her_badge}\n"

                content_map[protocol]["content"].append(header + content_body.strip() + "\n\n---\n")
                content_map[protocol]["toc"].append(f"- [{name}{her_badge}](#{anchor})")
                assigned = True
                break

        if not assigned:
            protocol = "symphony_collective_protocol.md"
            content_body = content
            frontmatter_match = re.search(
                r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL | re.MULTILINE
            )
            if frontmatter_match:
                content_body = content[frontmatter_match.end() :].strip()
            content_body = re.sub(
                r"^[A-Za-z0-9_]+\s*≝\s*\{\s*\.\.\.\s*\}\s*$", "", content_body, flags=re.MULTILINE
            )
            content_body = re.sub(r"```[a-z]*\s*\n\s*```", "", content_body)

            her_badge = " ⚠️ [HERITAGE: 待重新消化]" if is_heritage else ""
            anchor = re.sub(r"[^a-zA-Z0-9_-]", "", name.lower())
            header = f"<a id='{anchor}'></a>\n### [未分类] 源自: {name}{her_badge}\n"

            content_map[protocol]["content"].append(header + content_body.strip() + "\n\n---\n")
            content_map[protocol]["toc"].append(f"- [[未分类] {name}{her_badge}](#{anchor})")

    # 写入目标文件
    Path(DISTILLED_DIR).mkdir(parents=True, exist_ok=True)
    for protocol, data in content_map.items():
        target_path = Path(DISTILLED_DIR) / protocol

        title = protocol.replace("_", " ").replace(".md", "").title()
        formalism = FORMALISMS.get(protocol, "")

        final_doc = generate_frontmatter(protocol)
        final_doc += f"\n# {title}\n\n"
        final_doc += f"## 0. 形式化摘要 ≝\n```logic\n{formalism}\n```\n\n"
        final_doc += "## 目录 (Table of Contents)\n"
        final_doc += "\n".join(data["toc"]) + "\n\n"
        final_doc += "## 聚合条文 (Aggregated Clauses)\n\n"
        final_doc += "".join(data["content"])

        target_path.write_text(final_doc, encoding="utf-8")
        print(f"✅ 已完美重构 {protocol} (共 {len(data['content'])} 条)")


if __name__ == "__main__":
    distill()
