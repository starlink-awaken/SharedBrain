#!/usr/bin/env python3
"""
TODO 扫描与分类脚本
用于技术债务治理 Phase 1

功能:
1. 扫描所有 TODO 标记
2. 按文件/模块分类
3. 评估优先级 (P0/P1/P2)
4. 生成处理清单
"""

import os
import re
import json
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict

# 项目根目录
PROJECT_ROOT = Path("/Users/xiamingxing/Library/Mobile Documents/com~apple~CloudDocs/SharedBrain")

# TODO 模式
TODO_PATTERN = re.compile(r'#?\s*TODO[:：]?\s*(.*)', re.IGNORECASE)
FIXME_PATTERN = re.compile(r'#?\s*FIXME[:：]?\s*(.*)', re.IGNORECASE)

# 优先级关键词
P0_KEYWORDS = ['bug', 'error', 'crash', 'fail', 'security', '漏洞', '错误', '崩溃']
P1_KEYWORDS = ['feature', 'implement', 'refactor', 'optimize', '功能', '优化', '重构']
P2_KEYWORDS = ['cleanup', 'improve', 'nice', 'optional', '清理', '改进']

def classify_priority(content: str) -> str:
    """根据内容分类优先级"""
    content_lower = content.lower()

    # 检查 P0
    for kw in P0_KEYWORDS:
        if kw in content_lower:
            return 'P0'

    # 检查 P1
    for kw in P1_KEYWORDS:
        if kw in content_lower:
            return 'P1'

    # 检查 P2
    for kw in P2_KEYWORDS:
        if kw in content_lower:
            return 'P2'

    return 'P2'  # 默认 P2

def get_module(path: Path) -> str:
    """获取模块路径"""
    try:
        rel = path.relative_to(PROJECT_ROOT)
        parts = rel.parts
        if len(parts) > 1:
            return parts[0]
        return 'root'
    except:
        return 'unknown'

def scan_file(path: Path) -> list:
    """扫描单个文件"""
    results = []

    try:
        # 跳过二进制文件和大型文件
        if path.stat().st_size > 1024 * 1024:  # > 1MB
            return results

        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for i, line in enumerate(f, 1):
                # 检查 TODO
                todo_match = TODO_PATTERN.search(line)
                if todo_match:
                    content = todo_match.group(1).strip()
                    priority = classify_priority(content)
                    results.append({
                        'type': 'TODO',
                        'line': i,
                        'content': content,
                        'priority': priority,
                        'file': str(path.relative_to(PROJECT_ROOT))
                    })

                # 检查 FIXME
                fixme_match = FIXME_PATTERN.search(line)
                if fixme_match:
                    content = fixme_match.group(1).strip()
                    results.append({
                        'type': 'FIXME',
                        'line': i,
                        'content': content,
                        'priority': 'P0',  # FIXME 默认为 P0
                        'file': str(path.relative_to(PROJECT_ROOT))
                    })
    except Exception as e:
        print(f"Error scanning {path}: {e}")

    return results

def scan_project():
    """扫描整个项目"""
    all_todos = []
    stats = {
        'total': 0,
        'P0': 0,
        'P1': 0,
        'P2': 0,
        'FIXME': 0,
        'by_module': defaultdict(int)
    }

    # 扫描所有文件
    extensions = ['.py', '.md', '.yaml', '.yml', '.json', '.sh', '.ts', '.js']

    for ext in extensions:
        for path in PROJECT_ROOT.rglob(f'*{ext}'):
            # 跳过特定目录
            skip_dirs = ['.venv', 'node_modules', '.git', '__pycache__', '.pytest_cache']
            if any(s in path.parts for s in skip_dirs):
                continue
            # 跳过扫描脚本自身
            if 'todo-scanner' in str(path):
                continue

            todos = scan_file(path)
            all_todos.extend(todos)

    # 统计
    for todo in all_todos:
        stats['total'] += 1
        stats[todo['priority']] += 1

        if todo['type'] == 'FIXME':
            stats['FIXME'] += 1

        module = todo['file'].split('/')[0]
        stats['by_module'][module] += 1

    return all_todos, stats

def generate_report(todos: list, stats: dict):
    """生成处理报告"""

    report = []
    report.append("# TODO 扫描报告")
    report.append(f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"\n## 统计概览")
    report.append(f"\n| 指标 | 数量 |")
    report.append(f"|------|------|")
    report.append(f"| 总计 | {stats['total']} |")
    report.append(f"| P0 (紧急) | {stats['P0']} |")
    report.append(f"| P1 (重要) | {stats['P1']} |")
    report.append(f"| P2 (一般) | {stats['P2']} |")
    report.append(f"| FIXME | {stats['FIXME']} |")

    report.append(f"\n## 按模块分布")
    report.append(f"\n| 模块 | 数量 |")
    report.append(f"|------|------|")
    for module, count in sorted(stats['by_module'].items(), key=lambda x: -x[1]):
        report.append(f"| {module} | {count} |")

    # 按优先级分组
    report.append(f"\n## P0 待处理清单")
    p0_todos = [t for t in todos if t['priority'] == 'P0']
    for todo in p0_todos[:20]:  # 只显示前20个
        report.append(f"- [{todo['type']}] {todo['file']}:{todo['line']} - {todo['content'][:80]}")

    if len(p0_todos) > 20:
        report.append(f"\n... 共 {len(p0_todos)} 个 P0 项")

    return "\n".join(report)

def main():
    print("🔍 开始扫描 TODO...")

    todos, stats = scan_project()

    print(f"\n✅ 扫描完成!")
    print(f"   总计: {stats['total']} 个")
    print(f"   P0: {stats['P0']} 个")
    print(f"   P1: {stats['P1']} 个")
    print(f"   P2: {stats['P2']} 个")

    # 生成报告
    report = generate_report(todos, stats)
    report_path = PROJECT_ROOT / "06-context" / "01-rfc" / "active" / "todo-scan-report.md"

    # 确保目录存在
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"\n📄 报告已生成: {report_path}")

    # 保存 JSON 数据
    json_path = PROJECT_ROOT / "06-context" / "01-rfc" / "active" / "todo-scan-data.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump({
            'stats': dict(stats),
            'todos': todos
        }, f, ensure_ascii=False, indent=2)

    print(f"📊 数据已保存: {json_path}")

if __name__ == "__main__":
    main()
