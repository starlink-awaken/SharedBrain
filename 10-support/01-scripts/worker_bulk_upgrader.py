#!/usr/bin/env python3
import os
import re

WORKERS_DIR = "05-actors/03-workers"
EXCLUDE = ["@worker-claude.md", "@worker-kiro.md", "@worker-open-code.md", "@worker-antigravity.md"]

def upgrade_worker(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update Soul Interface Version
    new_content = re.sub(r'\*\*Soul Interface Version\*\*:\s*.*', '**Soul Interface Version**: 4.0 (Lite)', content)
    
    # 2. Add Protocol-T Level to Capabilities
    if "Protocol-T Level" not in new_content:
        # Try to find [8] 能力 or Capabilities section
        cap_match = re.search(r'(### \[8\] 能力 \(Capabilities\).*?\n)', new_content, re.DOTALL)
        if cap_match:
            # Check if it's a list or a table
            if "|" in new_content[cap_match.end():cap_match.end()+100]:
                # Table format
                table_header_match = re.search(r'(\|Capability\|Strength\|.*?\n\|:---\|:---\|.*?\n)', new_content[cap_match.end():], re.IGNORECASE)
                if table_header_match:
                    new_content = new_content[:cap_match.end() + table_header_match.end()] + "| **Protocol-T** | **Tier-2** | 🔴 | **Standard Level** |\n" + new_content[cap_match.end() + table_header_match.end():]
            else:
                # List format
                new_content = new_content[:cap_match.end()] + "- **Protocol-T Level**: `Tier-2` (Standard)\n" + new_content[cap_match.end():]

    # 3. Add Protocol requirement to Delivery
    if "Protocol-T 分析" not in new_content:
        del_match = re.search(r'(### \[12\] 交付标准 \(Delivery\).*?\n)', new_content, re.DOTALL)
        if del_match:
            if "|" in new_content[del_match.end():del_match.end()+100]:
                # Table format
                new_content = new_content[:del_match.end()] + "| 协议 | **必须执行 Protocol-T 分析 (针对重大变更)** |\n" + new_content[del_match.end():]
            else:
                # List format
                new_content = new_content[:del_match.end()] + "- **协议**: 必须执行 Protocol-T 分析 (针对重大变更)\n" + new_content[del_match.end():]

    if new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        return True
    return False

def main():
    upgraded = 0
    for filename in os.listdir(WORKERS_DIR):
        if filename.startswith("@worker-") and filename.endswith(".md") and filename not in EXCLUDE:
            if upgrade_worker(os.path.join(WORKERS_DIR, filename)):
                print(f"✅ Upgraded: {filename}")
                upgraded += 1
    
    print(f"Total upgraded: {upgraded}")

if __name__ == "__main__":
    main()
