#!/usr/bin/env python3
"""
批量为报告文件添加标准元数据头
"""
import os
import re
import glob

def get_type_from_filename(filepath):
    """从文件名推断报告类型"""
    basename = os.path.basename(filepath).lower()
    if 'ops' in basename or 'operation' in basename:
        return 'Operations'
    elif 'arc' in basename or 'architecture' in basename:
        return 'Architecture'
    elif 'res' in basename or 'research' in basename:
        return 'Research'
    return 'General'

def get_date_from_filename(filepath):
    """从文件名提取日期"""
    basename = os.path.basename(filepath)
    match = re.search(r'(\d{8})', basename)
    if match:
        date = match.group(1)
        return f"{date[:4]}-{date[4:6]}-{date[6:8]}"
    return "2026-02-15"

def add_metadata_to_report(filepath):
    """为报告文件添加元数据"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')

    # 找到第一个 # 标题行
    title_line_idx = -1
    for i, line in enumerate(lines):
        if line.strip().startswith('# '):
            title_line_idx = i
            title = line.strip()[2:]  # 去掉 # 前缀
            break

    if title_line_idx == -1:
        print(f"  ⚠️  无标题: {filepath}")
        return False

    # 检查是否已有元数据
    if '**Status**:' in lines[min(1, len(lines)-1)]:
        print(f"  ⏭️  已存在: {filepath}")
        return False

    # 生成元数据
    report_type = get_type_from_filename(filepath)
    date = get_date_from_filename(filepath)

    metadata = f"""**Status**: COMPLETED
**Version**: 1.0
**Created**: {date}
**Updated**: 2026-02-15
**Layer**: L3 战略层
**Authority**: @Prime
**Owner**: @CTO
**Type**: {report_type}

---

"""

    # 插入元数据
    new_lines = lines[:title_line_idx] + [lines[title_line_idx], "", metadata] + lines[title_line_idx+1:]
    new_content = '\n'.join(new_lines)

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)

    print(f"  ✅ 修复: {filepath}")
    return True

def main():
    base_path = "/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedBrain/09-output/01-reports"

    # 查找所有 md 文件
    md_files = glob.glob(f"{base_path}/**/*.md", recursive=True)

    print(f"找到 {len(md_files)} 个报告文件")

    fixed = 0
    for filepath in md_files:
        if add_metadata_to_report(filepath):
            fixed += 1

    print(f"\n完成! 修复了 {fixed} 个文件")

if __name__ == "__main__":
    main()
