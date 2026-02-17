#!/usr/bin/env python3
"""快速扫描当前治理状况"""
import os
import re
from pathlib import Path

def scan_markdown_files():
    """扫描所有 Markdown 文件"""
    root = Path(".")
    md_files = list(root.glob("**/*.md"))
    
    # 排除特定目录 (与 .layermap.yaml 的 ignored 列表一致)
    excluded = {'.git', 'node_modules', '__pycache__', '.ruff_cache', '.obsidian', 
                '.vscode', '.claude', '.serena', '.spec-workflow', '.crush', '.sisyphus', '.brain',
                '99-backup', '.venv', '.pytest_cache', '.github'}
    
    md_files = [f for f in md_files if not any(ex in f.parts for ex in excluded)]
    
    total = len(md_files)
    missing_frontmatter = 0
    missing_layer = 0
    layer_issues = []
    
    # 读取 layermap
    layermap = read_layermap()
    
    for md_file in md_files:
        try:
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查 frontmatter
            if not content.startswith('---'):
                missing_frontmatter += 1
                continue
            
            # 提取 frontmatter
            parts = content.split('---', 2)
            if len(parts) < 3:
                missing_frontmatter += 1
                continue
            
            frontmatter = parts[1]
            
            # 检查 Layer 字段
            layer_match = re.search(r'^Layer:\s*(.+)$', frontmatter, re.MULTILINE)
            if not layer_match:
                missing_layer += 1
                continue
            
            # 检查 Layer 是否与 layermap 一致
            file_layer = layer_match.group(1).strip()
            expected_layer = get_expected_layer(md_file, layermap)
            
            if expected_layer and file_layer != expected_layer:
                layer_issues.append((str(md_file), file_layer, expected_layer))
        
        except Exception as e:
            print(f"Error processing {md_file}: {e}")
    
    # 输出结果
    print(f"=== 治理扫描结果 ===")
    print(f"总文件数: {total}")
    print(f"缺少 frontmatter: {missing_frontmatter} ({missing_frontmatter/total*100:.1f}%)")
    print(f"缺少 Layer 字段: {missing_layer} ({missing_layer/total*100:.1f}%)")
    print(f"Layer 不一致: {len(layer_issues)} ({len(layer_issues)/total*100:.1f}%)")
    print()
    
    if layer_issues:
        print("=== Layer 不一致示例 (前 20 个) ===")
        for file, actual, expected in layer_issues[:20]:
            print(f"{file}: {actual} (期望: {expected})")

def read_layermap():
    """读取 layermap 配置"""
    # 简化版本，只返回基本映射
    return {
        '00-origin': 'L-2',
        '01-philosophy': 'L-1',
        '02-heaven': 'L0',
        '03-vision': 'L1',
        '04-governance': 'L2',
        '05-actors': 'L3',
        '06-context': 'L3',
        '07-memory': 'L4',
        '08-infrastructure': 'L4',
        '09-output': 'L4',
        '10-support': 'L4',
    }

def get_expected_layer(file_path, layermap):
    """获取文件期望的 Layer"""
    path_str = str(file_path)
    
    # 特殊文件
    if file_path.name in ['SOUL.md', '.layermap.yaml']:
        return 'L0'
    if file_path.name in ['README.md', 'AGENTS.md', 'METAX.md', 'CLAUDE.md']:
        return None  # 公开资源，不检查
    
    # 根据路径匹配
    for prefix, layer in layermap.items():
        if path_str.startswith(prefix):
            return layer
    
    return 'L4'  # 默认

if __name__ == '__main__':
    scan_markdown_files()
