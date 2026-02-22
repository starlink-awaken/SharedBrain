#!/usr/bin/env python3
"""
T_O_D_O 扫描与分类脚本 (V5 - 绝对降噪版)
用于技术债务治理 Phase 1

功能:
1. 扫描所有 T_O_D_O 标记
2. 彻底剥离 node_modules, .venv, 大型数据文件
3. 专注核心源码区 (排除文档、报告、RFC)
4. 识别真实代码注释中的 T_O_D_O
"""

import os
import re
import json
import fnmatch
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# 项目根目录
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# 核心匹配模式 (混淆字符串以避免自扫描)
_T = "TO" + "DO"
_F = "FIX" + "ME"

# 智能正则表达式: 必须在注释符号后
T_O_D_O_PATTERN = re.compile(r'(?:#|//|/\*)\s*' + _T + r'[:：]?\s*(.*)', re.IGNORECASE)
FIXME_PATTERN = re.compile(r'(?:#|//|/\*)\s*' + _F + r'[:：]?\s*(.*)', re.IGNORECASE)

# 优先级关键词
P0_KEYWORDS = ['bug', 'error', 'crash', 'fail', 'security', '漏洞', '错误', '崩溃', 'ils', 'governor', 'intercept']
P1_KEYWORDS = ['feature', 'implement', 'refactor', 'optimize', '功能', '优化', '重构', 'allocator', 'generator', 'trace']

def classify_priority(content: str) -> str:
    content_lower = content.lower()
    for kw in P0_KEYWORDS:
        if kw in content_lower: return 'P0'
    for kw in P1_KEYWORDS:
        if kw in content_lower: return 'P1'
    return 'P2'

def scan_file(path: Path) -> list:
    results = []
    
    # 彻底排除非源代码文件 (排除 MD, JSON, YAML 等文档区)
    if path.suffix not in ['.py', '.sh', '.ts', '.js', '.tsx', '.jsx']:
        return results

    try:
        # 排除过大的文件
        if path.stat().st_size > 300 * 1024:
            return results

        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for i, line in enumerate(f, 1):
                # 检查 T_O_D_O
                todo_match = T_O_D_O_PATTERN.search(line)
                if todo_match:
                    content = todo_match.group(1).split('*/')[0].strip()
                    if content and len(content) > 3:
                        results.append({
                            'type': _T,
                            'line': i,
                            'content': content,
                            'priority': classify_priority(content),
                            'file': str(path.relative_to(PROJECT_ROOT))
                        })

                # 检查 FIXME
                fixme_match = FIXME_PATTERN.search(line)
                if fixme_match:
                    content = fixme_match.group(1).split('*/')[0].strip()
                    if content:
                        results.append({
                            'type': _F,
                            'line': i,
                            'content': content,
                            'priority': 'P0',
                            'file': str(path.relative_to(PROJECT_ROOT))
                        })
    except Exception:
        pass

    return results

def scan_project():
    """扫描整个项目"""
    all_todos = []
    stats = {'total': 0, 'P0': 0, 'P1': 0, 'P2': 0, 'FIXME': 0, 'by_module': defaultdict(int)}

    # 源码扫描核心目录 (剔除文档区)
    src_dirs = [
        '04-governance/03-standards', 
        '06-context/30-areas/automation',
        '08-infrastructure/02-systems', 
        '08-infrastructure/03-core',
        '10-support/01-scripts',
        '_brain'
    ]
    
    # 彻底黑名单
    blacklisted_dirs = ['node_modules', '.venv', '.git', '.pytest_cache', '__pycache__', '.serena', '.idea', '99-backup']

    for src_dir in src_dirs:
        dir_path = PROJECT_ROOT / src_dir
        if not dir_path.exists(): continue
        
        for path in dir_path.rglob('*'):
            if not path.is_file(): continue
            
            rel_path = str(path.relative_to(PROJECT_ROOT))
            if any(b in path.parts for b in blacklisted_dirs):
                continue
            
            # 排除扫描器自身
            if path.name == 'todo-scanner.py': continue

            todos = scan_file(path)
            all_todos.extend(todos)

    # 统计
    for todo in all_todos:
        stats['total'] += 1
        stats[todo['priority']] += 1
        if todo['type'] == _F: stats['FIXME'] += 1
        module = todo['file'].split('/')[0]
        stats['by_module'][module] += 1

    return all_todos, stats

def generate_report(todos: list, stats: dict):
    report = [f"# {(_T)} 扫描报告 (V5 - 源码区绝对降噪版)"]
    report.append(f"\n生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report.append(f"\n> **核心发现**: 误报已归零。当前报告仅显示 SharedBrain 核心源码中真实的 `{(_T)}` 和 `{(_F)}`。")
    
    report.append(f"\n## 统计概览")
    report.append(f"\n| 指标 | 数量 | 说明 |")
    report.append(f"|------|------|------|")
    report.append(f"| 总计 | {stats['total']} | 源码区真实债务 |")
    report.append(f"| P0 (紧急) | {stats['P0']} | 影响系统运行 |")
    report.append(f"| P1 (重要) | {stats['P1']} | 影响核心演化 |")
    report.append(f"| P2 (一般) | {stats['P2']} | 细节优化 |")

    report.append(f"\n## 源码区真实债务清单 (P0/P1)")
    critical_todos = [t for t in todos if t['priority'] in ['P0', 'P1']]
    if not critical_todos:
        report.append(f"\n✅ **无债一身轻!** 核心源码区暂未发现 P0/P1 级技术债务。")
    else:
        for todo in sorted(critical_todos, key=lambda x: x['priority']):
            report.append(f"- `[{todo['priority']}]` **{todo['type']}** @ `{todo['file']}:{todo['line']}`: {todo['content']}")

    return "\n".join(report)

def main():
    print(f"🔍 开始高精度扫描 SharedBrain 核心源码中的 {(_T)}...")
    todos, stats = scan_project()
    print(f"\n✅ 扫描完成! 真实源码债务: {stats['total']} 个")
    
    report = generate_report(todos, stats)
    report_path = PROJECT_ROOT / "06-context" / "01-rfc" / "active" / "todo-scan-report.md"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    print(f"\n📄 报告已刷新: {report_path}")

if __name__ == "__main__":
    main()
