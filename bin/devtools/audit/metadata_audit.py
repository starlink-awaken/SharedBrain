#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-03_document_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metadata Audit ≡ Module
# 内涵 ≝ {Metadata, Audit}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, MetadataAudit)}
# 功能 ⊢ {Metadata_Audit, Init_Metadata, Validate_Audit}
# =============================================================================

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Authority: AGENTS.md
Layer: L4-Operations
Created: 2026-03-07
Updated: 2026-03-07
Summary: 元数据审计工具 — 定期检查系统中所有文件的元数据完整性和合规性
Tags:
  - tool
  - audit
  - metadata
  - compliance
  - monitoring
---

元数据审计工具

定期扫描系统中的所有 Python 和 Markdown 文件，检查元数据完整性。
生成详细的审计报告，包括缺失元数据的文件、不完整的元数据等。
"""

import argparse
import os
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set, Tuple


# 必需的元数据字段
REQUIRED_FIELDS = {
    "python": ["Type:", "Status:", "Version:", "Owner:", "Authority:", "Layer:", "Summary:"],
    "markdown": ["Type:", "Status:", "Version:", "Owner:", "Authority:", "Summary:"]
}

# 排除的目录和文件
EXCLUDE_PATTERNS = [
    ".git",
    ".hypothesis",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "*.pyc",
    "*.pyo",
    "*.pyd",
    ".DS_Store"
]

# 排除的特殊文件
EXCLUDE_FILES = [
    "__init__.py",
    "conftest.py",
    "setup.py",
    "__main__.py",
    "version.py"
]


class MetadataAuditor:
    def __init__(self, root_dir: str = "."):
        self.root_dir = Path(root_dir).resolve()
        self.results = {
            "total_files": 0,
            "files_with_metadata": 0,
            "files_without_metadata": [],
            "files_with_incomplete_metadata": [],
            "files_by_type": defaultdict(int),
            "files_by_layer": defaultdict(int),
            "files_by_domain": defaultdict(int)
        }
    
    def should_exclude(self, path: Path) -> bool:
        """检查文件是否应该被排除"""
        path_str = str(path)
        
        # 检查排除模式
        for pattern in EXCLUDE_PATTERNS:
            if pattern in path_str:
                return True
        
        # 检查特殊文件
        if path.name in EXCLUDE_FILES:
            return True
        
        return False
    
    def extract_metadata(self, filepath: Path) -> Tuple[bool, Dict[str, str], List[str]]:
        """
        提取文件的元数据
        
        Returns:
            (has_metadata, metadata_dict, missing_fields)
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read(1000)  # 只读前 1000 字符
        except Exception as e:
            return False, {}, []
        
        # 检查是否有 YAML frontmatter
        if "---" not in content[:200]:
            return False, {}, []
        
        # 提取元数据块
        metadata_match = re.search(r'---\n(.*?)\n---', content, re.DOTALL)
        if not metadata_match:
            return False, {}, []
        
        metadata_text = metadata_match.group(1)
        metadata_dict = {}
        
        # 解析元数据字段
        for line in metadata_text.split('\n'):
            if ':' in line:
                key, value = line.split(':', 1)
                metadata_dict[key.strip() + ':'] = value.strip()
        
        # 检查必需字段
        file_type = "python" if filepath.suffix == ".py" else "markdown"
        required = REQUIRED_FIELDS[file_type]
        missing = [field for field in required if field not in metadata_dict]
        
        has_complete_metadata = len(missing) == 0
        
        return True, metadata_dict, missing
    
    def audit_file(self, filepath: Path):
        """审计单个文件"""
        self.results["total_files"] += 1
        
        has_metadata, metadata, missing_fields = self.extract_metadata(filepath)
        
        if not has_metadata:
            self.results["files_without_metadata"].append(str(filepath.relative_to(self.root_dir)))
        else:
            self.results["files_with_metadata"] += 1
            
            # 统计类型
            if "Type:" in metadata:
                file_type = metadata["Type:"]
                self.results["files_by_type"][file_type] += 1
            
            # 统计层级
            if "Layer:" in metadata:
                layer = metadata["Layer:"]
                self.results["files_by_layer"][layer] += 1
            
            # 检查不完整的元数据
            if missing_fields:
                self.results["files_with_incomplete_metadata"].append({
                    "file": str(filepath.relative_to(self.root_dir)),
                    "missing": missing_fields
                })
    
    def audit_directory(self, directory: Path = None):
        """审计整个目录"""
        if directory is None:
            directory = self.root_dir
        
        # 扫描 Python 文件
        for py_file in directory.rglob("*.py"):
            if not self.should_exclude(py_file):
                self.audit_file(py_file)
        
        # 扫描 Markdown 文件
        for md_file in directory.rglob("*.md"):
            if not self.should_exclude(md_file):
                self.audit_file(md_file)
    
    def generate_report(self, report_type: str = "summary") -> str:
        """生成审计报告"""
        total = self.results["total_files"]
        with_meta = self.results["files_with_metadata"]
        without_meta = len(self.results["files_without_metadata"])
        incomplete = len(self.results["files_with_incomplete_metadata"])
        
        compliance_rate = (with_meta / total * 100) if total > 0 else 0
        
        report = []
        report.append("=" * 80)
        report.append("元数据审计报告 (Metadata Audit Report)")
        report.append("=" * 80)
        report.append(f"审计时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"审计目录: {self.root_dir}")
        report.append("")
        
        # 总体统计
        report.append("## 总体统计")
        report.append("-" * 80)
        report.append(f"总文件数: {total}")
        report.append(f"包含元数据: {with_meta} ({compliance_rate:.1f}%)")
        report.append(f"缺失元数据: {without_meta}")
        report.append(f"元数据不完整: {incomplete}")
        report.append("")
        
        # 按类型统计
        if self.results["files_by_type"]:
            report.append("## 按类型统计")
            report.append("-" * 80)
            for file_type, count in sorted(self.results["files_by_type"].items()):
                report.append(f"  {file_type}: {count}")
            report.append("")
        
        # 按层级统计
        if self.results["files_by_layer"]:
            report.append("## 按层级统计")
            report.append("-" * 80)
            for layer, count in sorted(self.results["files_by_layer"].items()):
                report.append(f"  {layer}: {count}")
            report.append("")
        
        if report_type == "detailed":
            # 缺失元数据的文件
            if self.results["files_without_metadata"]:
                report.append("## 缺失元数据的文件")
                report.append("-" * 80)
                for filepath in sorted(self.results["files_without_metadata"])[:50]:
                    report.append(f"  ❌ {filepath}")
                if len(self.results["files_without_metadata"]) > 50:
                    report.append(f"  ... 还有 {len(self.results['files_without_metadata']) - 50} 个文件")
                report.append("")
            
            # 元数据不完整的文件
            if self.results["files_with_incomplete_metadata"]:
                report.append("## 元数据不完整的文件")
                report.append("-" * 80)
                for item in self.results["files_with_incomplete_metadata"][:30]:
                    report.append(f"  ⚠️  {item['file']}")
                    report.append(f"      缺失字段: {', '.join(item['missing'])}")
                if len(self.results["files_with_incomplete_metadata"]) > 30:
                    report.append(f"  ... 还有 {len(self.results['files_with_incomplete_metadata']) - 30} 个文件")
                report.append("")
        
        # 结论
        report.append("## 审计结论")
        report.append("-" * 80)
        if compliance_rate >= 95:
            report.append("✅ 优秀 - 元数据完整性达到 95% 以上")
        elif compliance_rate >= 80:
            report.append("⚠️  良好 - 元数据完整性在 80-95% 之间，建议继续改进")
        else:
            report.append("❌ 需要改进 - 元数据完整性低于 80%，需要立即补充")
        
        report.append("")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def save_report(self, output_file: str, report_type: str = "summary"):
        """保存审计报告到文件"""
        report = self.generate_report(report_type)
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ 审计报告已保存到: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="元数据审计工具 - 检查系统中所有文件的元数据完整性"
    )
    parser.add_argument(
        "--directory",
        default=".",
        help="要审计的目录（默认: 当前目录）"
    )
    parser.add_argument(
        "--report",
        choices=["summary", "detailed", "weekly"],
        default="summary",
        help="报告类型（summary: 摘要, detailed: 详细, weekly: 每周报告）"
    )
    parser.add_argument(
        "--output",
        help="输出文件路径（不指定则打印到标准输出）"
    )
    
    args = parser.parse_args()
    
    # 创建审计器
    auditor = MetadataAuditor(args.directory)
    
    print("🔍 开始审计元数据...")
    auditor.audit_directory()
    
    # 生成报告
    if args.output:
        # 如果是 weekly 报告，使用时间戳命名
        if args.report == "weekly":
            timestamp = datetime.now().strftime("%Y-%m-%d")
            output_file = args.output.replace(".md", f"-{timestamp}.md")
        else:
            output_file = args.output
        
        auditor.save_report(output_file, args.report)
    else:
        # 打印到标准输出
        print(auditor.generate_report(args.report))


if __name__ == "__main__":
    main()
