#!/usr/bin/env python3
"""查找缺少 frontmatter 或 Layer 的文件"""
import re
from pathlib import Path

root = Path(".")
md_files = list(root.glob("**/*.md"))

# 排除目录
excluded = {'.git', 'node_modules', '__pycache__', '.ruff_cache', '.obsidian', 
            '.vscode', '.claude', '.serena', '.spec-workflow', '.crush', '.sisyphus', '.brain',
            '99-backup', '.venv', '.pytest_cache', '.github'}
md_files = [f for f in md_files if not any(ex in f.parts for ex in excluded)]

print("=== 缺少 frontmatter 的文件 ===")
for md_file in md_files:
    try:
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if not content.startswith('---'):
            print(f"  {md_file}")
    except Exception:
        pass

print("\n=== 缺少 Layer 字段的文件 ===")
for md_file in md_files:
    try:
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if not content.startswith('---'):
            continue
        
        parts = content.split('---', 2)
        if len(parts) < 3:
            continue
        
        frontmatter = parts[1]
        layer_match = re.search(r'^Layer:\s*(.+)$', frontmatter, re.MULTILINE)
        
        if not layer_match:
            # 检查是否是公开资源
            file_name = md_file.name
            if file_name not in ['README.md', 'AGENTS.md', 'METAX.md', 'CLAUDE.md']:
                print(f"  {md_file}")
    except Exception:
        pass
