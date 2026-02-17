#!/usr/bin/env python3
"""
通用批量元数据修复脚本
支持所有类型的Markdown文件
"""
import os
import re
import glob

def detect_type(filepath):
    """从文件路径推断类型"""
    path = filepath.lower()
    if 'template' in path:
        return 'Template'
    elif 'pattern' in path or 'capability' in path:
        return 'Pattern'
    elif 'workflow' in path or 'skill' in path:
        return 'Workflow'
    elif 'log' in path or 'session' in path:
        return 'Log'
    else:
        return 'General'

def get_date_from_content(filepath):
    """尝试从文件内容提取日期"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read(2000)

        patterns = [
            r'(\d{4})-(\d{2})-(\d{2})',
            r'(\d{8})',
        ]

        for pattern in patterns:
            match = re.search(pattern, content)
            if match:
                if len(match.group()) == 10:
                    return match.group()
                elif len(match.group()) == 8:
                    d = match.group()
                    return f"{d[:4]}-{d[4:6]}-{d[6:8]}"
    except:
        pass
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
    if '**Status**:' in first_lines or '**Status**:' in first_lines:
        print(f"  ⏭️  已存在: {filepath}")
        return False

    file_type = detect_type(filepath)
    date = get_date_from_content(filepath)

    metadata = f"""**Status**: ACTIVE
**Version**: 1.0
**Created**: {date}
**Updated**: 2026-02-15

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

    # 查找所有10-support下的md文件
    files_to_fix = []
    for root, dirs, files in os.walk(f"{base_path}/10-support"):
        for f in files:
            if f.endswith('.md'):
                files_to_fix.append(os.path.join(root, f))

    print(f"找到 {len(files_to_fix)} 个待修复文件")

    fixed = 0
    for filepath in files_to_fix:
        if add_metadata(filepath):
            fixed += 1

    print(f"\n完成! 修复了 {fixed} 个文件")

if __name__ == "__main__":
    main()
