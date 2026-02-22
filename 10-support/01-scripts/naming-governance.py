#!/usr/bin/env python3
import os
import re
from pathlib import Path

# 配置根目录
ROOT = Path(__file__).resolve().parent.parent.parent
TARGET_DIRS = ["06-context/30-areas/rfc/active", "07-memory/01-feedback", "07-memory/05-knowledge", "06-context/30-areas/rfc/archive"]

# 1. 定义重命名映射 (旧文件名 -> 新文件名)
# 遵循 L2 双横杠规约: 类型--语义--日期.md
RENAME_MAP = {
    # RFCs
    "rfc--layer-promotion-protocol-20260215.md": "rfc--layer-promotion--20260215.md",
    "rfc--synapse--protocol-v2-20260215.md": "rfc--synapse-v2--20260215.md",
    "rfc--standardized--review--process-20260214.md": "rfc--review-process--20260214.md",
    "rfc--task--dispatch--system-20260214.md": "rfc--task-dispatch--20260214.md",
    "rfc--three--realms--architecture-20260213.md": "rfc--3ra-arch--20260213.md",
    "rfc--personnel--governance-20260213.md": "rfc--personnel-gov--20260213.md",
    "rfc--organizational--governance-20260214.md": "rfc--org-gov--20260214.md",
    "rfc--committee--structure--standardization-20260212.md": "rfc--committee-structure--20260212.md",
    "rfc--formalizing--agent--governance-20260211.md": "rfc--formalize-agent-gov--20260211.md",
    "rfc--governance--freeze-20260213.md": "rfc--governance-freeze--20260213.md",
    "rfc--report--governance.md": "rfc--report-gov--20260214.md",
    "rfc--role--runtime--infrastructure-20260212.md": "rfc--role-runtime-infra--20260212.md",
    "rfc--task--priority--accountability-20260212.md": "rfc--task-priority--20260212.md",
    "rfc--synapse--protocol-v1-20260212.md": "rfc--synapse-v1--20260212.md",
    "rfc-ai--agent--engine-v3-20260211.md": "rfc--ai-agent-v3--20260211.md",
    "rfc-daa--mechanism-20260213.md": "rfc--daa-mechanism--20260213.md",
    "rfc--layer-promotion-protocol--antigravity--review--v2-20260215.md": "feedback--antigravity--lpp-v2--20260215.md",
    
    # Feedbacks
    "0-a-7--worker--kiro-代-claude-delivery.md": "feedback--kiro--task-0-a-7-obo-claude--20260213.md",
    "0-a-8--worker--open-code-delivery-代-codex.md": "feedback--open-code--task-0-a-8-obo-codex--20260213.md",
    "si-7.1--worker--kiro-delivery.md": "feedback--kiro--task-si-7-1--20260213.md",
    "v1--worker--kiro-代-open-code-delivery.md": "feedback--kiro--task-v1-obo-open-code--20260213.md",
    "rfc--report--governance--execution-20260214.md": "feedback--trae--report-gov-exec--20260214.md",
    "rfc--report--governance--worker--claude-review-20260214.md": "feedback--claude--report-gov-review--20260214.md",
    "rfc--review--role-runtime--worker--copilot-delivery.md": "feedback--copilot--role-runtime-delivery--20260214.md",
    "rfc--synapse--open-code-delivery-20260212.md": "feedback--open-code--synapse-v1-delivery--20260212.md",
    "startup-超级个体演进逻辑.md": "startup--solo-evolution-logic--20260211.md",
    
    # Props & Archive
    "prop--broken--link--repair--mechanism-20260214.md": "prop--link-repair--20260214.md",
    "prop--strategy-manager--dispatch--optimization-20260213.md": "prop--dispatch-opt--20260213.md",
    "rfc--architecture-v2--genesis-20260211-deprecated.md": "rfc--archive-v2-genesis--20260211.md",
    "rfc--structure--refactoring-20260211-deprecated.md": "rfc--structure-refactoring--20260211.md",
    "rfc--three--realms--architecture-v1-20260213--pre.md": "rfc--3ra-v1-pre--20260213.md"
}

def governance():
    all_md_files = list(ROOT.glob("**/*.md"))
    
    # 1. 执行物理重命名
    print(f"🚀 Starting Naming Governance...")
    renamed_count = 0
    actual_rename_map = {} # path -> path

    for old_name, new_name in RENAME_MAP.items():
        # 在目标目录中查找文件
        found = False
        for d in TARGET_DIRS:
            old_path = ROOT / d / old_name
            if old_path.exists():
                new_path = ROOT / d / new_name
                print(f"  [Move] {old_name} -> {new_name}")
                os.rename(old_path, new_path)
                actual_rename_map[old_name] = new_name
                renamed_count += 1
                found = True
                break
        if not found:
            print(f"  [Skip] {old_name} (not found)")

    # 2. 修复链接
    print(f"\n🧠 Fixing Synapse Links (Total files: {len(all_md_files)})...")
    fix_count = 0
    for md_file in all_md_files:
        if not md_file.exists(): continue
        
        content = md_file.read_text()
        original_content = content
        
        for old_name, new_name in actual_rename_map.items():
            # 匹配 markdown 链接 [text](old_name) 或 [text](./old_name)
            # 同时也匹配直接提及文件名的地方
            pattern = re.escape(old_name)
            content = re.sub(pattern, new_name, content)
            
        if content != original_content:
            md_file.write_text(content)
            fix_count += 1
            print(f"  [Link Fixed] {md_file.relative_to(ROOT)}")

    print(f"\n✅ Governance Complete!")
    print(f"  Files Renamed: {renamed_count}")
    print(f"  Files Updated: {fix_count}")

if __name__ == "__main__":
    governance()
