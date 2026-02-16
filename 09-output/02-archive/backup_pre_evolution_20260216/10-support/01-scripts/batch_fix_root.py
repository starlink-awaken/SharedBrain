#!/usr/bin/env python3
"""
批量修复根目录的缺失元数据文件
"""
import os
import re

def detect_type(filepath):
    """从文件路径推断类型"""
    path = filepath.lower()
    name = os.path.basename(path)
    if 'rfc' in name:
        return 'RFC'
    elif 'prop' in name:
        return 'Proposal'
    elif 'delivery' in name:
        return 'Delivery'
    elif 'review' in name:
        return 'Review'
    elif 'retro' in name:
        return 'Retro'
    elif 'feedback' in name:
        return 'Feedback'
    elif 'research' in name:
        return 'Research'
    elif 'report' in name:
        return 'Report'
    elif 'plan' in name:
        return 'Plan'
    elif 'derivation' in name:
        return 'Derivation'
    else:
        return 'General'

def get_date_from_filename(filepath):
    """从文件名提取日期"""
    name = os.path.basename(filepath)
    patterns = [
        r'(\d{8})',  # 20260214
        r'(\d{6})',  # 260214
    ]
    for pattern in patterns:
        match = re.search(pattern, name)
        if match:
            d = match.group()
            if len(d) == 8:
                return f"{d[:4]}-{d[4:6]}-{d[6:8]}"
    return "2026-02-15"

def add_metadata(filepath):
    """为文件添加元数据"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')
    title_line_idx = -1

    for i, line in enumerate(lines):
        if line.strip().startswith('# '):
            title_line_idx = i
            break

    if title_line_idx == -1:
        for i, line in enumerate(lines):
            if line.strip():
                title_line_idx = i
                break

    if title_line_idx == -1:
        print(f"  ⚠️  无法处理: {filepath}")
        return False

    # 检查是否已有元数据
    first_lines = '\n'.join(lines[:10])
    if '**Status**:' in first_lines:
        print(f"  ⏭️  已存在: {filepath}")
        return False

    file_type = detect_type(filepath)
    date = get_date_from_filename(filepath)

    metadata = f"""**Status**: ACTIVE
**Version**: 1.0
**Created**: {date}
**Updated**: 2026-02-15
**Type**: {file_type}

---

"""

    if title_line_idx == 0:
        new_lines = [lines[0], "", metadata] + lines[1:]
    else:
        new_lines = lines[:title_line_idx+1] + ["", metadata] + lines[title_line_idx+1:]

    new_content = '\n'.join(new_lines)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)

    print(f"  ✅ 修复: {filepath}")
    return True

def main():
    base_path = "/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedBrain"

    # 查找根目录下所有md文件
    files_to_fix = []
    for f in os.listdir(base_path):
        if f.endswith('.md'):
            filepath = os.path.join(base_path, f)
            # 跳过已有元数据的文件
            with open(filepath, 'r', encoding='utf-8') as file:
                content = file.read(500)
            if '**Status**:' not in content:
                files_to_fix.append(filepath)

    print(f"找到 {len(files_to_fix)} 个待修复文件")

    fixed = 0
    for filepath in files_to_fix:
        if add_metadata(filepath):
            fixed += 1

    print(f"\n完成! 修复了 {fixed} 个文件")

if __name__ == "__main__":
    main()
