#!/usr/bin/env python3
"""分析治理问题按目录分布"""
import re
from pathlib import Path
from collections import defaultdict

# Read all markdown files
root = Path(".")
md_files = list(root.glob("**/*.md"))

# Exclude directories (与 .layermap.yaml 的 ignored 列表一致)
excluded = {'.git', 'node_modules', '__pycache__', '.ruff_cache', '.obsidian', 
            '.vscode', '.claude', '.serena', '.spec-workflow', '.crush', '.sisyphus', '.brain',
            '99-backup', '.venv', '.pytest_cache', '.github'}
md_files = [f for f in md_files if not any(ex in f.parts for ex in excluded)]

# Count issues by directory
issues_by_dir = defaultdict(lambda: {'missing_frontmatter': 0, 'missing_layer': 0, 'layer_mismatch': 0, 'total': 0})

layermap = {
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
    '99-backup': 'L4',
}

def get_expected_layer(file_path):
    path_str = str(file_path)
    if file_path.name == 'SOUL.md':
        return 'L0'
    if file_path.name in ['README.md', 'AGENTS.md', 'METAX.md', 'CLAUDE.md']:
        return None
    for prefix, layer in layermap.items():
        if path_str.startswith(prefix):
            return layer
    return 'L4'

for md_file in md_files:
    # Get top-level directory
    if len(md_file.parts) > 1:
        top_dir = md_file.parts[0]
    else:
        top_dir = '(root)'
    
    issues_by_dir[top_dir]['total'] += 1
    
    try:
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if not content.startswith('---'):
            issues_by_dir[top_dir]['missing_frontmatter'] += 1
            continue
        
        parts = content.split('---', 2)
        if len(parts) < 3:
            issues_by_dir[top_dir]['missing_frontmatter'] += 1
            continue
        
        frontmatter = parts[1]
        layer_match = re.search(r'^Layer:\s*(.+)$', frontmatter, re.MULTILINE)
        
        if not layer_match:
            issues_by_dir[top_dir]['missing_layer'] += 1
            continue
        
        file_layer = layer_match.group(1).strip()
        expected_layer = get_expected_layer(md_file)
        
        if expected_layer and file_layer != expected_layer:
            issues_by_dir[top_dir]['layer_mismatch'] += 1
    
    except Exception as e:
        pass

# Sort by total issues
sorted_dirs = sorted(issues_by_dir.items(), 
                    key=lambda x: x[1]['layer_mismatch'] + x[1]['missing_layer'] + x[1]['missing_frontmatter'], 
                    reverse=True)

print('=== 按目录统计治理问题 ===')
print(f"{'目录':<30} {'总文件':<10} {'缺frontmatter':<15} {'缺Layer':<10} {'Layer不一致':<12}")
print('-' * 80)

for dir_name, stats in sorted_dirs[:20]:
    total_issues = stats['missing_frontmatter'] + stats['missing_layer'] + stats['layer_mismatch']
    if total_issues > 0:
        print(f"{dir_name:<30} {stats['total']:<10} {stats['missing_frontmatter']:<15} {stats['missing_layer']:<10} {stats['layer_mismatch']:<12}")
