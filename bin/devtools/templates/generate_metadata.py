#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-03_document_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Generate Metadata ≡ Module
# 内涵 ≝ {Generate, Metadata}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, GenerateMetadata)}
# 功能 ⊢ {Generate_Metadata, Init_Generate, Validate_Metadata}
# =============================================================================

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Authority: AGENTS.md
Layer: L4-Operations
Created: 2026-03-07
Updated: 2026-03-07
Summary: 元数据模板生成器 — 为新文件生成符合全息标准的 YAML frontmatter 元数据
Tags:
  - tool
  - metadata
  - template
  - generator
  - automation
---

元数据模板生成器

根据文件类型和层级自动生成符合 R0-ACT-SYS-AX01-10 标准的元数据模板。
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path


# 元数据模板
METADATA_TEMPLATES = {
    "test": """\"\"\"
---
Type: Test
Status: ACTIVE
Layer: {layer}
Version: 1.0.0
Owner: '@{owner}'
Authority: {authority}
Created: {date}
Updated: {date}
Summary: {summary}
Tags:
  - test
  - {domain}
---

{description}
\"\"\"""",
    
    "organ": """\"\"\"
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@{owner}'
Authority: {authority}
Layer: {layer}
Created: {date}
Updated: {date}
Constraint: "[!!] {constraint}"
Summary: {summary}
Tags:
  - organ
  - {domain}
---

{description}
\"\"\"""",
    
    "framework": """\"\"\"
---
Type: Framework
Status: ACTIVE
Version: 1.0.0
Owner: '@{owner}'
Authority: {authority}
Layer: {layer}
Created: {date}
Updated: {date}
Constraint: "[!!] {constraint}"
Summary: {summary}
Tags:
  - framework
  - {domain}
---

{description}
\"\"\"""",
    
    "infrastructure": """\"\"\"
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@{owner}'
Authority: {authority}
Layer: {layer}
Created: {date}
Updated: {date}
Constraint: "[!!] {constraint}"
Summary: {summary}
Tags:
  - infrastructure
  - {domain}
---

{description}
\"\"\"""",
    
    "documentation": """---
Type: Documentation
Status: ACTIVE
Layer: {layer}
Version: 1.0.0
Owner: '@{owner}'
Authority: {authority}
Created: {date}
Updated: {date}
Summary: {summary}
Tags:
  - documentation
  - {domain}
---

# {title}

{description}
""",
    
    "report": """---
Type: Report
Status: ACTIVE
Layer: {layer}
Version: 1.0.0
Owner: '@{owner}'
Authority: {authority}
Created: {date}
Updated: {date}
Summary: {summary}
Tags:
  - report
  - {domain}
---

# {title}

{description}
"""
}


def detect_file_type(filepath: str) -> str:
    """根据文件路径检测文件类型"""
    path = Path(filepath)
    
    # 测试文件
    if path.name.startswith("test_"):
        return "test"
    
    # 文档文件
    if path.suffix == ".md":
        if "report" in path.name.lower():
            return "report"
        return "documentation"
    
    # Python 代码文件
    if path.suffix == ".py":
        # 根据路径判断
        if "organs" in str(path):
            return "organ"
        elif "engine" in str(path) or "base" in path.name:
            return "framework"
        else:
            return "infrastructure"
    
    return "organ"


def detect_layer(filepath: str) -> str:
    """根据文件路径检测层级"""
    path_str = str(filepath)
    
    if "Z-Spore" in path_str or "dna" in path_str:
        return "L-∞"
    elif "Z-Core" in path_str:
        return "L0"
    elif "Z-Microkernel" in path_str:
        return "L2"
    elif "organs/D-" in path_str:
        return "L3"
    elif "tests" in path_str:
        # 根据测试的目标确定层级
        if "Z-Microkernel" in path_str:
            return "L2"
        elif "organs/D-" in path_str:
            return "L3"
        return "L3"
    elif "docs" in path_str or "bin" in path_str:
        return "L4-Operations"
    
    return "L3"


def detect_domain(filepath: str) -> str:
    """根据文件路径检测所属域"""
    path_str = str(filepath)
    
    if "D-Execution" in path_str:
        return "execution"
    elif "D-Economy" in path_str:
        return "economy"
    elif "D-Memory" in path_str:
        return "memory"
    elif "D-Immunity" in path_str:
        return "immunity"
    elif "D-Genesis" in path_str:
        return "genesis"
    elif "D-Excretion" in path_str:
        return "excretion"
    elif "D-Gateway" in path_str:
        return "gateway"
    elif "D-Logos" in path_str:
        return "logos"
    elif "Z-Microkernel" in path_str:
        return "microkernel"
    elif "Z-Core" in path_str:
        return "core"
    elif "Z-Spore" in path_str:
        return "spore"
    
    return "system"


def detect_authority(filepath: str, file_type: str) -> str:
    """根据文件类型和路径检测权威来源"""
    path_str = str(filepath)
    
    # 测试文件指向被测试模块的 AGENTS.md
    if file_type == "test":
        if "organs/D-" in path_str:
            domain = detect_domain(filepath)
            return f"organs/D-{domain.capitalize()}/AGENTS.md"
        elif "Z-Microkernel" in path_str:
            return "nucleus/Z-Microkernel/AGENTS.md"
        return "AGENTS.md"
    
    # 器官文件指向域的 AGENTS.md
    if "organs/D-" in path_str:
        domain = detect_domain(filepath)
        return f"organs/D-{domain.capitalize()}/AGENTS.md"
    
    # 微内核文件指向公理
    if "Z-Microkernel" in path_str:
        return "nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md"
    
    # 核心文件指向基因组
    if "Z-Core" in path_str:
        return "nucleus/Z-Core/L0-Genome/AGENTS.md"
    
    # 文档文件指向根 AGENTS.md
    return "AGENTS.md"


def generate_metadata(
    filepath: str,
    file_type: str = None,
    layer: str = None,
    domain: str = None,
    owner: str = "Kiro",
    summary: str = None,
    description: str = None,
    constraint: str = None,
    title: str = None
) -> str:
    """生成元数据模板"""
    
    # 自动检测
    if not file_type:
        file_type = detect_file_type(filepath)
    if not layer:
        layer = detect_layer(filepath)
    if not domain:
        domain = detect_domain(filepath)
    
    authority = detect_authority(filepath, file_type)
    date = datetime.now().strftime("%Y-%m-%d")
    
    # 默认值
    if not summary:
        filename = Path(filepath).stem
        summary = f"TODO: Add summary for {filename}"
    
    if not description:
        description = "TODO: Add detailed description"
    
    if not constraint:
        constraint = "TODO_CONSTRAINT"
    
    if not title:
        title = Path(filepath).stem.replace("_", " ").replace("-", " ").title()
    
    # 获取模板
    template = METADATA_TEMPLATES.get(file_type, METADATA_TEMPLATES["organ"])
    
    # 填充模板
    metadata = template.format(
        layer=layer,
        owner=owner,
        authority=authority,
        date=date,
        summary=summary,
        description=description,
        constraint=constraint,
        domain=domain,
        title=title
    )
    
    return metadata


def main():
    parser = argparse.ArgumentParser(
        description="生成符合全息标准的元数据模板"
    )
    parser.add_argument(
        "--file",
        required=True,
        help="目标文件路径"
    )
    parser.add_argument(
        "--type",
        choices=["test", "organ", "framework", "infrastructure", "documentation", "report"],
        help="文件类型（自动检测）"
    )
    parser.add_argument(
        "--layer",
        help="架构层级（自动检测）"
    )
    parser.add_argument(
        "--domain",
        help="所属域（自动检测）"
    )
    parser.add_argument(
        "--owner",
        default="Kiro",
        help="所有者（默认: Kiro）"
    )
    parser.add_argument(
        "--summary",
        help="一句话摘要"
    )
    parser.add_argument(
        "--description",
        help="详细描述"
    )
    parser.add_argument(
        "--constraint",
        help="约束声明（仅代码文件）"
    )
    parser.add_argument(
        "--output",
        action="store_true",
        help="输出到文件（否则打印到标准输出）"
    )
    
    args = parser.parse_args()
    
    # 生成元数据
    metadata = generate_metadata(
        filepath=args.file,
        file_type=args.type,
        layer=args.layer,
        domain=args.domain,
        owner=args.owner,
        summary=args.summary,
        description=args.description,
        constraint=args.constraint
    )
    
    if args.output:
        # 写入文件开头
        if os.path.exists(args.file):
            with open(args.file, 'r') as f:
                content = f.read()
            
            with open(args.file, 'w') as f:
                f.write(metadata + "\n\n" + content)
            
            print(f"✅ Metadata added to {args.file}")
        else:
            # 创建新文件
            with open(args.file, 'w') as f:
                f.write(metadata + "\n")
            
            print(f"✅ Created {args.file} with metadata")
    else:
        # 打印到标准输出
        print(metadata)


if __name__ == "__main__":
    main()
