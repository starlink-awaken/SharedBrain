#!/usr/bin/env python3
"""修复 Layer 字段的引号问题"""
import re
from pathlib import Path

def fix_layer_quotes(file_path):
    """移除 Layer 字段值周围的引号"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否有 frontmatter
        if not content.startswith('---'):
            return False, "No frontmatter"
        
        parts = content.split('---', 2)
        if len(parts) < 3:
            return False, "Invalid frontmatter"
        
        frontmatter = parts[1]
        body = parts[2]
        
        # 查找 Layer 字段 (匹配带引号的值)
        layer_match = re.search(r'^Layer:\s*(["\']?)(.+?)\1\s*$', frontmatter, re.MULTILINE)
        if not layer_match:
            return False, "No Layer field"
        
        quote_char = layer_match.group(1)
        layer_value = layer_match.group(2).strip()
        
        # 检查是否有引号
        if quote_char:
            # 替换 frontmatter 中的 Layer 字段，移除引号
            new_frontmatter = re.sub(
                r'^Layer:\s*["\'](.+?)["\']\s*$',
                f'Layer: {layer_value}',
                frontmatter,
                flags=re.MULTILINE
            )
            
            # 重新组合文件
            new_content = f"---{new_frontmatter}---{body}"
            
            # 写回文件
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            return True, f"Fixed: '{layer_value}' → {layer_value}"
        
        return False, "No quotes found"
    
    except Exception as e:
        return False, f"Error: {e}"

def main():
    # 扫描所有 Markdown 文件
    root = Path(".")
    md_files = list(root.glob("**/*.md"))
    
    # 排除目录
    excluded = {'.git', 'node_modules', '__pycache__', '.ruff_cache', '.obsidian', 
                '.vscode', '.claude', '.serena', '.spec-workflow', '.crush', '.sisyphus', '.brain',
                '99-backup', '.venv', '.pytest_cache', '.github'}
    md_files = [f for f in md_files if not any(ex in f.parts for ex in excluded)]
    
    fixed_count = 0
    
    print("=== 修复 Layer 字段引号 ===")
    
    for md_file in md_files:
        success, message = fix_layer_quotes(md_file)
        if success:
            print(f"✓ {md_file}: {message}")
            fixed_count += 1
    
    print(f"\n总共修复: {fixed_count} 个文件")

if __name__ == '__main__':
    main()
