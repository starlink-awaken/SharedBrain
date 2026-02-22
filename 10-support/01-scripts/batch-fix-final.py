#!/usr/bin/env python3
"""
批量修复缺失元数据的文件
"""
import os
import re

def detect_type(filepath):
    """从文件路径推断类型"""
    name = os.path.basename(filepath).lower()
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
    elif 'survey' in name:
        return 'Survey'
    elif 'task' in name or 'backlog' in name:
        return 'Task'
    elif 'bulletin' in name:
        return 'Bulletin'
    elif 'worker' in name:
        return 'Worker'
    elif 'arc--' in name:
        return 'Architecture'
    elif 'startup' in name:
        return 'Startup'
    else:
        return 'General'

def get_date_from_filename(filepath):
    """从文件名提取日期"""
    name = os.path.basename(filepath)
    patterns = [
        r'(\d{8})',
        r'(\d{6})',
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
    if '**Status**:' in first_lines or '**Status**:' in first_lines:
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

    # 需要修复的文件列表
    files_to_fix = [
        "06-context/30-areas/rfc/archive/rfc--three--realms--architecture-v1-20260213--pre.md",
        "08-infrastructure/01-hive/Archive/bulletin-2026-02-12.md",
        "07-memory/05-knowledge/ai--infrastructure--survey.md",
        "07-memory/05-knowledge/startup-超级个体演进逻辑.md",
        "07-memory/01-feedback/r-2--worker--open-code-delivery.md",
        "07-memory/01-feedback/0-a-8--worker--open-code-delivery-代-codex.md",
        "07-memory/01-feedback/0-a-8--worker--open-code-delivery.md",
        "08-infrastructure/01-hive/Inbox/worker--gemini-cli.md",
        "08-infrastructure/01-hive/Inbox/worker--kiro.md",
        "08-infrastructure/01-hive/Inbox/worker--copilot.md",
        "08-infrastructure/01-hive/Inbox/worker--codex.md",
        "08-infrastructure/01-hive/Bulletin/bulletin-2026-02-12.md",
        "09-output/02-archive/Superseded/tasks--active--sprint-v1.md",
        "09-output/02-archive/Superseded/tasks--backlog-v1.md",
        "09-output/01-09-output/01-reports/Architecture/20260212-arc--soul--gods--architecture--analysis.md",
        "09-output/01-09-output/01-reports/Architecture/20260214-arc--shared-brain--blueprint.md",
    ]

    print(f"找到 {len(files_to_fix)} 个待修复文件")

    fixed = 0
    for f in files_to_fix:
        filepath = os.path.join(base_path, f)
        if os.path.exists(filepath):
            if add_metadata(filepath):
                fixed += 1
        else:
            print(f"  ⚠️  文件不存在: {filepath}")

    print(f"\n完成! 修复了 {fixed} 个文件")

if __name__ == "__main__":
    main()
